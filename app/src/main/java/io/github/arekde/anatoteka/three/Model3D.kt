package io.github.arekde.anatoteka.three

import android.content.Context
import androidx.annotation.DrawableRes
import androidx.annotation.StringRes
import io.github.arekde.anatoteka.R
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.abs
import kotlin.math.sqrt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

enum class Quality(val file: String, @param:StringRes val label: Int) {
    LOW("oszczedna", R.string.quality_low),
    HIGH("wysoka", R.string.quality_high),
}

enum class Sex(val suffix: String, @param:StringRes val label: Int, @param:DrawableRes val icon: Int) {
    @SerialName("m") MALE("", R.string.male, R.drawable.ic_male),
    @SerialName("k") FEMALE("_k", R.string.female, R.drawable.ic_female),
}

/** Który z zapisanych modeli pokazać. */
data class Variant(val quality: Quality = Quality.HIGH, val sex: Sex = Sex.MALE) {
    val file get() = "model/${quality.file}${sex.suffix}.fz3d"
}

enum class PartKind {
    @SerialName("kosc") BONE,
    @SerialName("miesien") MUSCLE,
    @SerialName("P") ORIGIN,
    @SerialName("K") INSERTION,
    @SerialName("nerw") NERVE,
    /** Mięsień uproszczony do widoku całego ciała. */
    @SerialName("cialo") BODY_MUSCLE,
    /** To, na czym mięśnie kończą się poza kośćmi: gałka oczna, pasma i rozcięgna. */
    @SerialName("tlo") BACKDROP,
    @SerialName("tetnica") ARTERY,
    @SerialName("zyla") VEIN,
    @SerialName("narzad") ORGAN,
    /** Więzadło, torebka, chrząstka stawu, kaletka, pochewka albo troczek. */
    @SerialName("staw") JOINT,
    /** Powięź albo przegroda międzymięśniowa. */
    @SerialName("powiez") FASCIA;

    val isVessel get() = this == ARTERY || this == VEIN
}

/** Z czego jest część szkieletu. */
enum class Tissue {
    @SerialName("kosc") BONE,
    @SerialName("chrzastka") CARTILAGE,
    @SerialName("zab") TOOTH,
}

/** Część modelu: pozycje są zapisane jako ułamki pudełka [lo, lo + size]. Lewe odbicie ma ujemną szerokość. */
@Serializable
data class Part(
    @SerialName("typ") val kind: PartKind,
    val id: String,
    @SerialName("v0") val firstVertex: Int,
    @SerialName("v") val vertexCount: Int,
    @SerialName("i0") val firstIndex: Int,
    @SerialName("i") val indexCount: Int,
    val lo: FloatArray,
    @SerialName("roz") val size: FloatArray,
    @SerialName("lewa") val mirrored: Boolean = false,
    @SerialName("tkanka") val tissue: Tissue = Tissue.BONE,
    /** Własna barwa (liniowa) naczynia, narządu albo części stawu. */
    @SerialName("kolor") val color: FloatArray? = null,
    /** Torebka, błona albo powięź: prześwituje, żeby było widać, co jest pod nią. */
    @SerialName("przezroczyste") val seeThrough: Boolean = false,
    /** Pokazywana tylko na swojej stronie, bo powtarza albo zasłania inne części. */
    @SerialName("osobno") val separate: Boolean = false,
) {
    /** Nazwa bez oznaczenia lewej strony. */
    val name: String get() = id.removeSuffix(Model3D.LEFT)

    /** Odległość punktu od pudełka; 0, gdy leży w środku. */
    fun distance(p: FloatArray): Float {
        val d = FloatArray(3) { a -> maxOf(minOf(lo[a], lo[a] + size[a]) - p[a], p[a] - maxOf(lo[a], lo[a] + size[a]), 0f) }
        return sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
    }
}

class Box(val lo: FloatArray, val hi: FloatArray) {
    val center get() = FloatArray(3) { (lo[it] + hi[it]) / 2 }
    fun extent(axis: Int) = hi[axis] - lo[axis]
    fun isNear(p: Part) = (0..2).all { a ->
        val from = minOf(p.lo[a], p.lo[a] + p.size[a])
        from < hi[a] && from + abs(p.size[a]) > lo[a]
    }

    companion object {
        fun around(parts: List<Part>) = Box(
            FloatArray(3) { a -> parts.minOf { minOf(it.lo[a], it.lo[a] + it.size[a]) } },
            FloatArray(3) { a -> parts.maxOf { maxOf(it.lo[a], it.lo[a] + it.size[a]) } },
        )
    }
}

/** Wspólny model całego ciała. Format opisuje ilustracje/eksport3d.py. */
class Model3D(
    val parts: List<Part>,
    /** Kości, które mają być widoczne przy danym mięśniu. */
    val bonesFor: Map<String, List<String>>,
    /** Gałęzie podświetlane razem z nerwem. */
    private val branches: Map<String, List<String>>,
    /** Warstwa mięśnia: 1 leży pod skórą, 3 najgłębiej. */
    private val depths: Map<String, Int>,
    val vertices: ByteBuffer,
    val indices: ByteBuffer,
) {
    private val byKind = parts.groupBy { it.kind to it.id }

    val skeleton: List<Part> = parts.filter { it.kind == PartKind.BONE }
    /** Mięśnie po prawej stronie, w pełnej dokładności. */
    val muscles: List<Part> = parts.filter { it.kind == PartKind.MUSCLE && !it.mirrored }
    /** Mięśnie obu stron: uproszczone, jeśli model ma taką wersję. */
    val bodyMuscles: List<Part> = parts.filter { it.kind == PartKind.BODY_MUSCLE }.let { simple ->
        val ids = simple.mapTo(HashSet()) { it.id.removeSuffix(LEFT) }
        simple + parts.filter { it.kind == PartKind.MUSCLE && it.id.removeSuffix(LEFT) !in ids }
    }
    val backdrop: List<Part> = parts.filter { it.kind == PartKind.BACKDROP }
    val nerves: List<Part> = parts.filter { it.kind == PartKind.NERVE }
    val vessels: List<Part> = parts.filter { it.kind.isVessel }
    /** Narządy całego ciała. Przezroczyste, np. rogówka i opłucna, są tylko na swoich stronach. */
    val organs: List<Part> = parts.filter { it.kind == PartKind.ORGAN && !it.separate && !it.seeThrough }
    // Więzadło karkowe, pasma i rozcięgna leżą w tle, bo kończą się na nich mięśnie, ale należą też do stawów i powięzi.
    val joints: List<Part> = parts.filter { it.kind == PartKind.JOINT || it.kind == PartKind.BACKDROP && it.name == NUCHAL_LIGAMENT }
    val fasciae: List<Part> = parts.filter { it.kind == PartKind.FASCIA || it.kind == PartKind.BACKDROP && it.name != NUCHAL_LIGAMENT && !isOrgan(it) }

    fun parts(kind: PartKind, id: String): List<Part> = byKind[kind to id].orEmpty()
    fun bones(muscle: String): List<Part> = bonesFor[muscle].orEmpty().flatMap { parts(PartKind.BONE, it) + parts(PartKind.BACKDROP, it) }
    fun depth(muscle: String): Int = depths[muscle.removeSuffix(LEFT)] ?: DEPTHS
    /** Mięśnie, które stykają się z danym albo leżą tuż obok niego. */
    fun neighbours(muscle: String): List<Part> {
        val box = Box.around(parts(PartKind.MUSCLE, muscle).ifEmpty { return emptyList() })
        return muscles.filter { it.id != muscle && box.isNear(it) }
    }
    fun vessel(id: String): List<Part> = parts(PartKind.ARTERY, id) + parts(PartKind.VEIN, id)
    fun joint(id: String): List<Part> = parts(PartKind.JOINT, id) + parts(PartKind.FASCIA, id) + parts(PartKind.BACKDROP, id)
    /** Kilka części tła, np. gałka oczna, jest też narządami. */
    fun isOrgan(p: Part): Boolean = parts(PartKind.ORGAN, p.id).isNotEmpty()
    /** Części z [from], które leżą przy podanych, ale nie należą do nich. */
    fun near(main: List<Part>, from: List<Part>): List<Part> {
        val box = Box.around(main.ifEmpty { return emptyList() })
        return from.filter { it !in main && box.isNear(it) }
    }
    fun nerve(id: String): List<Part> = (listOf(id) + branches[id].orEmpty()).flatMap { parts(PartKind.NERVE, it) }
    fun hasAttachments(muscle: String) =
        parts(PartKind.ORIGIN, muscle).isNotEmpty() || parts(PartKind.INSERTION, muscle).isNotEmpty()

    /** Najbliższa część trafiona promieniem i odległość do niej. */
    fun nearest(origin: FloatArray, dir: FloatArray, candidates: List<Part>): Pair<Part, Float>? {
        var best = Float.MAX_VALUE
        var hit: Part? = null
        for (part in candidates) {
            if (!hitsBox(part, origin, dir)) continue
            val t = hitTriangles(part, origin, dir)
            if (t < best) { best = t; hit = part }
        }
        return hit?.let { it to best }
    }

    /** Część, której wierzchołek leży na ekranie najbliżej punktu, ale nie dalej niż [radius] i nie głębiej niż [maxDepth]. */
    fun nearestVertex(candidates: List<Part>, m: FloatArray, px: Float, py: Float, width: Int, height: Int, radius: Float, maxDepth: Float): Part? {
        var best = radius * radius
        var hit: Part? = null
        for (p in candidates) {
            var at = p.firstVertex * VERTEX_BYTES
            repeat(p.vertexCount) {
                val x = p.lo[0] + (vertices.getShort(at).toInt() and 0xFFFF) / 65535f * p.size[0]
                val y = p.lo[1] + (vertices.getShort(at + 2).toInt() and 0xFFFF) / 65535f * p.size[1]
                val z = p.lo[2] + (vertices.getShort(at + 4).toInt() and 0xFFFF) / 65535f * p.size[2]
                at += VERTEX_BYTES
                val w = m[3] * x + m[7] * y + m[11] * z + m[15] // głębokość przed kamerą
                if (w <= 0f || w > maxDepth) return@repeat
                val dx = ((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) / 2 * width - px
                val dy = (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) / 2 * height - py
                val d = dx * dx + dy * dy
                if (d < best) { best = d; hit = p }
            }
        }
        return hit
    }

    private fun hitsBox(p: Part, o: FloatArray, d: FloatArray): Boolean {
        var near = 0f
        var far = Float.MAX_VALUE
        for (a in 0..2) {
            if (d[a] == 0f) {
                if ((o[a] - p.lo[a]) * (o[a] - p.lo[a] - p.size[a]) > 0f) return false
                continue
            }
            val t1 = (p.lo[a] - o[a]) / d[a]
            val t2 = (p.lo[a] + p.size[a] - o[a]) / d[a]
            near = maxOf(near, minOf(t1, t2))
            far = minOf(far, maxOf(t1, t2))
        }
        return near <= far
    }

    private fun hitTriangles(p: Part, o: FloatArray, d: FloatArray): Float {
        val v = FloatArray(9)
        var best = Float.MAX_VALUE
        for (i in 0 until p.indexCount step 3) {
            for (k in 0..2) {
                val index = indices.getShort((p.firstIndex + i + k) * 2).toInt() and 0xFFFF
                val at = (p.firstVertex + index) * VERTEX_BYTES
                for (a in 0..2) v[k * 3 + a] = p.lo[a] + (vertices.getShort(at + a * 2).toInt() and 0xFFFF) / 65535f * p.size[a]
            }
            val t = rayTriangle(o, d, v)
            if (t < best) best = t
        }
        return best
    }

    companion object {
        const val VERTEX_BYTES = 12
        /** Końcówka nazw części po lewej stronie ciała. */
        const val LEFT = ".l"
        const val DEPTHS = 3
        const val EYE = "galka_oczna"
        private const val NUCHAL_LIGAMENT = "wiezadlo_karkowe"

        @Serializable
        private data class Header(
            val wierzcholki: Int, val indeksy: Int, val czesci: List<Part>, val widok: Map<String, List<String>>,
            val galezie: Map<String, List<String>>, val warstwy: Map<String, Int>,
        )

        fun read(input: InputStream): Model3D {
            val bytes = input.readBytes()
            val buf = ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.LITTLE_ENDIAN).put(bytes).flip() as ByteBuffer
            require(String(bytes, 0, 4, Charsets.US_ASCII) == "FZ3D") { "To nie jest plik modelu" }
            val headerSize = buf.getInt(4)
            val h = Json.decodeFromString<Header>(String(bytes, 8, headerSize, Charsets.UTF_8))
            fun slice(from: Int, size: Int) = (buf.duplicate().position(from).limit(from + size) as ByteBuffer).slice().order(ByteOrder.LITTLE_ENDIAN)
            val v = 8 + headerSize
            val i = v + h.wierzcholki * VERTEX_BYTES
            return Model3D(h.czesci, h.widok, h.galezie, h.warstwy, slice(v, h.wierzcholki * VERTEX_BYTES), slice(i, h.indeksy * 2))
        }

        private val lock = Mutex()
        @Volatile private var cached: Pair<Variant, Model3D>? = null
        private fun loaded(variant: Variant) = cached?.takeIf { it.first == variant }?.second

        /** W pamięci trzymamy tylko jeden model naraz. Blokada działa poza wątkiem ekranu, żeby zamknięty w trakcie ekran jej nie zatrzymał. */
        suspend fun load(context: Context, variant: Variant): Model3D = loaded(variant) ?: withContext(Dispatchers.IO) {
            lock.withLock { loaded(variant) ?: context.assets.open(variant.file).use(::read).also { cached = variant to it } }
        }
    }
}
