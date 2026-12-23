package io.github.arekde.anatoteka.data

import android.content.Context
import androidx.annotation.StringRes
import io.github.arekde.anatoteka.R
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class Group(
    val id: String,
    @SerialName("nazwa") val name: String,
    /** Okolica ciała, do której należy dział mięśni. */
    val region: String = "",
)

/** Jedno miejsce przyczepu. */
@Serializable
data class Attachment(
    /** Część mięśnia, która się tu przyczepia, np. „głowa długa”. Pusta, gdy cały mięsień. */
    @SerialName("czesc") val part: String = "",
    @SerialName("opis") val place: String,
) {
    override fun toString() = if (part.isEmpty()) place else "$part: $place"
}

@Serializable
data class Muscle(
    val id: String,
    @SerialName("nazwa") val name: String,
    /** Na listy: po polsku „Naramienny” zamiast „Mięsień naramienny”, bo powtarzane słowo tylko przeszkadza. */
    @SerialName("krotka") val shortName: String,
    val lat: String,
    @SerialName("grupa") val group: String,
    @SerialName("poczatek") val origin: List<Attachment>,
    @SerialName("koniec") val insertion: List<Attachment>,
    @SerialName("nerwy") val nerves: List<String>,
    @SerialName("nerwOpis") val nerveText: String,
    @SerialName("korzenie") val roots: String,
    @SerialName("funkcje") val functions: List<String>,
    @SerialName("uwagi") val notes: String,
    /** Znaczniki miejsc przyczepów: dwa mięśnie ze wspólnym znacznikiem nie mogą się mylić w quizie. */
    @SerialName("mP") val originSites: Set<String>,
    @SerialName("mK") val insertionSites: Set<String>,
    /** Zastrzeżenie do rysunku; taki mięsień nie trafia do pytań „Jaki to mięsień?”. */
    @SerialName("rysUwaga") val imageNote: String = "",
)

@Serializable
data class Illustration(
    @SerialName("plik") val file: String,
    @SerialName("tryb") val mode: String,
    @SerialName("ujecie") val view: String,
    @SerialName("P") val showsOrigin: Boolean = false,
    @SerialName("K") val showsInsertion: Boolean = false,
) {
    val isAttachments get() = mode == "przyczepy"
    @get:StringRes
    val label: Int
        get() = when {
            !isAttachments -> VIEW_LABELS.getValue(view)
            showsOrigin && showsInsertion -> R.string.both_attachments
            showsOrigin -> R.string.origin
            else -> R.string.insertion
        }
}

private val VIEW_LABELS = mapOf(
    "przod" to R.string.view_front, "tyl" to R.string.view_back, "bok" to R.string.view_side, "przysrodek" to R.string.view_medial,
    "gora" to R.string.view_above, "dol" to R.string.view_below, "z_gory" to R.string.view_above, "z_dolu" to R.string.view_below,
    "podeszwa" to R.string.view_sole, "wnetrze" to R.string.view_inside, "wnetrze_bok" to R.string.view_inside,
)

/** Nazwa jednej części modelu 3D, np. „Żebro IV” na stronie „Żebra” albo „Kresa biała”, która nie ma strony. */
@Serializable
data class NamedPart(val id: String, @SerialName("nazwa") val name: String, val lat: String)

/** Strona o kości albo grupie kości. */
@Serializable
data class Bone(
    val id: String,
    @SerialName("nazwa") val name: String,
    val lat: String,
    @SerialName("dzial") val region: String,
    @SerialName("elementy") val landmarks: List<String>,
    @SerialName("laczy") val joints: List<String>,
    @SerialName("uwagi") val notes: String,
    @SerialName("czesci") val parts: List<NamedPart>,
    /** Mięśnie, które się tu zaczynają i kończą. */
    @SerialName("poczatki") val origins: List<String>,
    @SerialName("konce") val insertions: List<String>,
)

@Serializable
data class Nerve(
    val id: String,
    @SerialName("nazwa") val name: String,
    val lat: String,
    @SerialName("dzial") val region: String,
    @SerialName("korzenie") val roots: String,
    @SerialName("przebieg") val course: String,
    /** Unerwiane mięśnie spoza atlasu i uściślenia. */
    @SerialName("ruch") val motor: List<String>,
    @SerialName("czucie") val sensory: String,
    @SerialName("uszkodzenie") val injury: String,
    @SerialName("modelUwaga") val modelNote: String,
    /** Mięśnie z atlasu. */
    @SerialName("miesnie") val muscles: List<String>,
)

@Serializable
private data class ContentFile(
    val calosc: Map<String, String>,
    val regiony: List<Group>,
    val grupy: List<Group>,
    val nerwySzersze: Map<String, List<String>>,
    val funkcjePokrewne: List<Set<String>>,
    val nerwy: Map<String, String>,
    val funkcje: Map<String, String>,
    val miesnie: List<Muscle>,
    val dzialyKosci: List<Group>,
    val kosci: List<Bone>,
    val dzialyNerwow: List<Group>,
    val opisyNerwow: List<Nerve>,
    val pasma: List<NamedPart>,
)

class Content(
    private val wholeTitles: Map<String, String>,
    /** Okolice ciała, na które dzielą się działy mięśni. */
    val regions: List<Group>,
    val groups: List<Group>,
    /** Nerw → sploty i pnie, od których odchodzi. Jako odpowiedź w quizie też byłyby prawdziwe. */
    private val widerNerves: Map<String, List<String>>,
    /** Działania tak bliskie, że w quizie nie mogą stać obok siebie. */
    private val relatedFunctions: List<Set<String>>,
    /** Nazwy nerwów do odpowiedzi w quizie, małą literą. */
    val nerves: Map<String, String>,
    val functions: Map<String, String>,
    val muscles: List<Muscle>,
    private val illustrations: Map<String, List<Illustration>>,
    val boneRegions: List<Group>,
    val bones: List<Bone>,
    val nerveRegions: List<Group>,
    val nerveList: List<Nerve>,
    /** Pasma, rozcięgna i inne części modelu, które nie są kością, mięśniem ani nerwem. */
    bands: List<NamedPart>,
) {
    private val byId = muscles.associateBy { it.id }
    private val groupNames = groups.associate { it.id to it.name }
    private val regionOf = groups.associate { it.id to it.region }

    private val bonesById = bones.associateBy { it.id }
    private val bonesByPart = bones.flatMap { b -> b.parts.map { it.id to (b to it) } }.toMap()
    private val nervesById = nerveList.associateBy { it.id }
    private val bandsById = bands.associateBy { it.id }

    fun muscle(id: String): Muscle? = byId[id]
    fun region(m: Muscle): String = regionOf.getValue(m.group)
    /** [id] to dział („bark”) albo cała okolica („gorna”). */
    fun belongs(m: Muscle, id: String): Boolean = m.group == id || region(m) == id
    fun isWiderNerve(nerve: String, wider: String): Boolean = wider in widerNerves[nerve].orEmpty()
    fun areRelated(a: String, b: String): Boolean = a == b || relatedFunctions.any { a in it && b in it }
    fun bone(id: String): Bone? = bonesById[id]
    fun nerve(id: String): Nerve? = nervesById[id]

    fun band(id: String): NamedPart? = bandsById[id]

    /** Tytuł widoku całego ciała: „miesnie”, „kosci” albo „nerwy”. */
    fun wholeTitle(kind: String): String = wholeTitles.getValue(kind)

    /** Strona i nazwa dla części modelu. Lewa strona ma w modelu końcówkę „.l”. */
    fun bonePart(id: String): Pair<Bone, NamedPart>? = bonesByPart[id.removeSuffix(".l")]
    fun groupName(id: String): String = groupNames.getValue(id)
    fun illustrations(id: String): List<Illustration> = illustrations[id].orEmpty()
    fun mainImage(id: String): String? = illustrations(id).firstOrNull { !it.isAttachments }?.file

    /** Rysunek przyczepu; najlepiej zbliżenie tylko tego jednego. */
    fun attachmentImage(id: String, origin: Boolean): String? = illustrations(id)
        .filter { if (origin) it.showsOrigin else it.showsInsertion }
        .minByOrNull { it.showsOrigin && it.showsInsertion }?.file

    /** Wyjaśnienie, dlaczego na rysunkach nie ma któregoś przyczepu. Null, gdy są oba. */
    @StringRes
    fun missingAttachments(m: Muscle): Int? {
        val shown = illustrations(m.id).filter { it.isAttachments }
        return when {
            shown.isEmpty() -> if (bones.any { m.id in it.origins || m.id in it.insertions }) R.string.tiny_attachments else R.string.no_attachments
            shown.none { it.showsInsertion } -> R.string.no_insertion
            shown.none { it.showsOrigin } -> R.string.no_origin
            else -> null
        }
    }

    fun functionTexts(m: Muscle): List<String> = m.functions.map(functions::getValue)

    fun search(query: String, group: String?): List<Muscle> {
        return muscles.filter { m -> (group == null || belongs(m, group)) && matches(query, "${m.name} ${m.lat} ${m.nerveText}") }
    }

    fun searchBones(query: String, region: String?): List<Bone> = bones.filter { b ->
        (region == null || b.region == region) && matches(query, "${b.name} ${b.lat} ${b.landmarks} ${b.parts.map { it.name + " " + it.lat }}")
    }

    fun searchNerves(query: String, region: String?): List<Nerve> = nerveList.filter { n ->
        (region == null || n.region == region) &&
            matches(query, "${n.name} ${n.lat} ${n.motor} ${n.muscles.map { byId.getValue(it).name }}")
    }

    private fun matches(query: String, text: String): Boolean {
        val t = normalize(text)
        return normalize(query).split(' ').all { it in t }
    }

    companion object {
        private val json = Json { ignoreUnknownKeys = true }

        fun parse(content: String, illustrations: String): Content {
            val f = json.decodeFromString<ContentFile>(content)
            return Content(
                f.calosc, f.regiony, f.grupy, f.nerwySzersze, f.funkcjePokrewne, f.nerwy, f.funkcje, f.miesnie, json.decodeFromString(illustrations),
                f.dzialyKosci, f.kosci, f.dzialyNerwow, f.opisyNerwow, f.pasma,
            )
        }

        /** [language] to nazwa pliku z treścią, taka sama jak w zasobach (R.string.language). */
        fun load(context: Context, language: String): Content {
            fun read(name: String) = context.assets.open(name).bufferedReader().use { it.readText() }
            return parse(read("tresc/$language.json"), read("ilustracje.json"))
        }

        /** Wyszukiwanie bez znaków narodowych: „lopatki” znajduje „łopatki”, a „musculo” „músculo”. */
        fun normalize(s: String): String =
            java.text.Normalizer.normalize(s.lowercase(), java.text.Normalizer.Form.NFD)
                .replace(Regex("\\p{M}+"), "").replace('ł', 'l').replace("ß", "ss").replace('-', ' ')
    }
}
