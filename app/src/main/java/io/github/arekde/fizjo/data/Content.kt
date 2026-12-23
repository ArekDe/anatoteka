package io.github.arekde.fizjo.data

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class Group(val id: String, @SerialName("nazwa") val name: String)

@Serializable
data class Muscle(
    val id: String,
    val pl: String,
    val lat: String,
    @SerialName("grupa") val group: String,
    @SerialName("poczatek") val origin: List<String>,
    @SerialName("koniec") val insertion: List<String>,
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
) {
    /** „Mięsień naramienny” → „Naramienny”: na liście powtarzane słowo tylko przeszkadza. */
    val shortName: String =
        pl.removePrefix("Mięsień ").removePrefix("Mięśnie ").replaceFirstChar { it.uppercase() }
}

@Serializable
data class Illustration(
    @SerialName("plik") val file: String,
    @SerialName("tryb") val mode: String,
    @SerialName("ujecie") val view: String,
    @SerialName("P") val showsOrigin: Boolean = false,
    @SerialName("K") val showsInsertion: Boolean = false,
) {
    val isAttachments get() = mode == "przyczepy"
    val label: String
        get() = when {
            !isAttachments -> VIEW_LABELS[view] ?: view
            showsOrigin && showsInsertion -> "Oba przyczepy"
            showsOrigin -> "Przyczep początkowy"
            else -> "Przyczep końcowy"
        }
}

private val VIEW_LABELS = mapOf(
    "przod" to "Przód", "tyl" to "Tył", "bok" to "Bok", "przysrodek" to "Przyśrodkowo", "gora" to "Góra", "dol" to "Od dołu",
)

@Serializable
private data class ContentFile(
    val grupy: List<Group>,
    val nerwy: Map<String, String>,
    val funkcje: Map<String, String>,
    val miesnie: List<Muscle>,
)

class Content(
    val groups: List<Group>,
    val nerves: Map<String, String>,
    val functions: Map<String, String>,
    val muscles: List<Muscle>,
    private val illustrations: Map<String, List<Illustration>>,
) {
    private val byId = muscles.associateBy { it.id }
    private val groupNames = groups.associate { it.id to it.name }

    fun muscle(id: String): Muscle? = byId[id]
    fun groupName(id: String): String = groupNames.getValue(id)
    fun illustrations(id: String): List<Illustration> = illustrations[id].orEmpty()
    fun mainImage(id: String): String? = illustrations(id).firstOrNull { !it.isAttachments }?.file

    /** Rysunek przyczepu; najlepiej zbliżenie tylko tego jednego. */
    fun attachmentImage(id: String, origin: Boolean): String? = illustrations(id)
        .filter { if (origin) it.showsOrigin else it.showsInsertion }
        .minByOrNull { it.showsOrigin && it.showsInsertion }?.file

    fun functionTexts(m: Muscle): List<String> = m.functions.map(functions::getValue)

    fun search(query: String, group: String?): List<Muscle> {
        val words = normalize(query).split(' ').filter { it.isNotBlank() }
        return muscles.filter { m ->
            (group == null || m.group == group) && words.all { w ->
                normalize("${m.pl} ${m.lat} ${m.nerveText}").contains(w)
            }
        }
    }

    companion object {
        private val json = Json { ignoreUnknownKeys = true }

        fun parse(content: String, illustrations: String): Content {
            val f = json.decodeFromString<ContentFile>(content)
            return Content(f.grupy, f.nerwy, f.funkcje, f.miesnie, json.decodeFromString(illustrations))
        }

        fun load(context: Context): Content {
            fun read(name: String) = context.assets.open(name).bufferedReader().use { it.readText() }
            return parse(read("tresc.json"), read("ilustracje.json"))
        }

        /** Wyszukiwanie bez polskich znaków: „lopatki” znajduje „łopatki”. */
        fun normalize(s: String): String =
            java.text.Normalizer.normalize(s.lowercase(), java.text.Normalizer.Form.NFD)
                .replace(Regex("\\p{M}+"), "").replace('ł', 'l').replace('-', ' ')
    }
}
