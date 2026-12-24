package io.github.arekde.anatoteka.data

import android.content.Context
import androidx.annotation.StringRes
import io.github.arekde.anatoteka.R
import io.github.arekde.anatoteka.three.Sex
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
    /** Płeć, u której mięsień występuje. Null, gdy u obu. */
    @SerialName("plec") val only: Sex? = null,
    /** Strona o kilku mięśniach naraz: pytania są wtedy w liczbie mnogiej. */
    @SerialName("mnogie") val many: Boolean = false,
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

/** Strona o naczyniu: tętnicy albo żyle z najbliższymi gałęziami. */
@Serializable
data class Vessel(
    val id: String,
    @SerialName("nazwa") val name: String,
    val lat: String,
    @SerialName("dzial") val region: String,
    @SerialName("przebieg") val course: String,
    /** Gałęzie tętnicy albo dopływy żyły. */
    @SerialName("galezie") val branches: List<String>,
    /** Co zaopatruje tętnica albo skąd zbiera krew żyła. */
    @SerialName("obszar") val area: String,
    @SerialName("uwagi") val notes: String,
    @SerialName("zyla") val isVein: Boolean = false,
    @SerialName("czesci") val parts: List<NamedPart>,
    /** Części narządów, przy których biegnie. */
    @SerialName("narzady") val organs: List<String> = emptyList(),
)

@Serializable
data class Organ(
    val id: String,
    @SerialName("nazwa") val name: String,
    val lat: String,
    @SerialName("dzial") val region: String,
    @SerialName("polozenie") val location: String,
    @SerialName("budowa") val structure: List<String>,
    @SerialName("czynnosc") val function: String,
    @SerialName("krew") val blood: String,
    @SerialName("nerwy") val nerves: String,
    @SerialName("uwagi") val notes: String,
    @SerialName("czesci") val parts: List<NamedPart>,
    /** Płeć, u której narząd występuje. Null, gdy u obu. */
    @SerialName("plec") val only: Sex? = null,
)

/** Ruch w stawie. */
@Serializable
data class Movement(
    /** Działanie, to samo co w opisach mięśni. */
    @SerialName("funkcja") val function: String,
    /** Przybliżony zakres, np. „80–90°”. Pusty, gdy nie da się go podać. */
    @SerialName("zakres") val range: String,
)

/** Strona o stawie, kaletkach, troczkach albo powięzi. */
@Serializable
data class Joint(
    val id: String,
    @SerialName("nazwa") val name: String,
    val lat: String,
    @SerialName("dzial") val region: String,
    @SerialName("opis") val summary: String,
    @SerialName("budowa") val structure: List<String>,
    @SerialName("nerwy") val nerves: String,
    @SerialName("uwagi") val notes: String,
    @SerialName("czesci") val parts: List<NamedPart>,
    /** Części szkieletu, które tworzą staw. Puste, gdy w widoku 3D ma być cały szkielet. */
    @SerialName("kosci") val bones: List<String>,
    /** Mięśnie, które powięź otacza albo których ścięgna przytrzymuje troczek. */
    @SerialName("miesnie") val muscles: List<String>,
    @SerialName("ruchy") val movements: List<Movement>,
    @SerialName("widok") val view: String,
    /** Widok 3D pokazuje obie strony ciała. */
    @SerialName("obie") val bothSides: Boolean = false,
    /** Kości stawu zasłaniają to, co najważniejsze, więc widok zaczyna się od przezroczystych. */
    @SerialName("xray") val xray: Boolean = false,
) {
    val isFascia get() = region == "powiezie"
    /** Prawdziwe połączenie kości, a nie kaletka, troczek albo powięź. */
    val joinsBones get() = !isFascia && region != "troczki" && region != "kaletki"
}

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
    val dzialyNaczyn: List<Group>,
    val naczynia: List<Vessel>,
    val dzialyNarzadow: List<Group>,
    val narzady: List<Organ>,
    val dzialyStawow: List<Group>,
    val stawy: List<Joint>,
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
    /** Osobne rysunki z modelu żeńskiego, tylko dla mięśni, które wyglądają na nich inaczej. */
    private val femaleIllustrations: Map<String, List<Illustration>>,
    val boneRegions: List<Group>,
    val bones: List<Bone>,
    val nerveRegions: List<Group>,
    val nerveList: List<Nerve>,
    /** Pasma, rozcięgna i inne części modelu, które nie są kością, mięśniem ani nerwem. */
    bands: List<NamedPart>,
    val vesselRegions: List<Group>,
    val vessels: List<Vessel>,
    val organSystems: List<Group>,
    val organs: List<Organ>,
    val jointRegions: List<Group>,
    val joints: List<Joint>,
) {
    private val byId = muscles.associateBy { it.id }
    private val groupNames = groups.associate { it.id to it.name }
    private val regionOf = groups.associate { it.id to it.region }

    private val bonesById = bones.associateBy { it.id }
    private val bonesByPart = bones.flatMap { b -> b.parts.map { it.id to (b to it) } }.toMap()
    private val nervesById = nerveList.associateBy { it.id }
    private val bandsById = bands.associateBy { it.id }
    private val vesselsById = vessels.associateBy { it.id }
    private val vesselsByPart = vessels.flatMap { v -> v.parts.map { it.id to (v to it) } }.toMap()
    private val organsById = organs.associateBy { it.id }
    private val organsByPart = organs.flatMap { o -> o.parts.map { it.id to (o to it) } }.toMap()
    private val jointsById = joints.associateBy { it.id }
    private val jointsByPart = joints.flatMap { j -> j.parts.map { it.id to (j to it) } }.toMap()
    /** Nazwy, które mają części kilku stron, np. „Torebka stawowa”. */
    private val sharedNames = joints.flatMap { it.parts }.groupingBy { it.name }.eachCount().filterValues { it > 1 }.keys

    fun muscle(id: String): Muscle? = byId[id]
    fun region(m: Muscle): String = regionOf.getValue(m.group)
    /** [id] to dział („bark”) albo cała okolica („gorna”). */
    fun belongs(m: Muscle, id: String): Boolean = m.group == id || region(m) == id
    fun isWiderNerve(nerve: String, wider: String): Boolean = wider in widerNerves[nerve].orEmpty()
    fun areRelated(a: String, b: String): Boolean = a == b || relatedFunctions.any { a in it && b in it }
    fun bone(id: String): Bone? = bonesById[id]
    fun nerve(id: String): Nerve? = nervesById[id]
    fun vessel(id: String): Vessel? = vesselsById[id]
    fun organ(id: String): Organ? = organsById[id]
    fun joint(id: String): Joint? = jointsById[id]

    fun band(id: String): NamedPart? = bandsById[id]

    /** Tytuł widoku całego ciała: „miesnie”, „kosci”, „stawy”, „nerwy”, „naczynia” albo „narzady”. */
    fun wholeTitle(kind: String): String = wholeTitles.getValue(kind)

    /** Strona i nazwa dla części modelu. Lewa strona ma w modelu końcówkę „.l”. */
    fun bonePart(id: String): Pair<Bone, NamedPart>? = bonesByPart[id.removeSuffix(".l")]
    fun vesselPart(id: String): Pair<Vessel, NamedPart>? = vesselsByPart[id.removeSuffix(".l")]
    fun organPart(id: String): Pair<Organ, NamedPart>? = organsByPart[id.removeSuffix(".l")]
    fun jointPart(id: String): Pair<Joint, NamedPart>? = jointsByPart[id.removeSuffix(".l")]
    fun isSharedName(part: NamedPart): Boolean = part.name in sharedNames
    /** Stawy, w których porusza się dana kość albo które ją łączą z sąsiednią. */
    fun jointsOf(b: Bone): List<Joint> = joints.filter { j -> j.joinsBones && b.parts.any { it.id in j.bones } }
    /** Strony kości, które tworzą staw. */
    fun bonesOf(j: Joint): List<Bone> = bones.filter { b -> b.parts.any { it.id in j.bones } }
    fun musclesFor(function: String): List<Muscle> = muscles.filter { function in it.functions }
    fun groupName(id: String): String = groupNames.getValue(id)
    fun illustrations(id: String, sex: Sex = Sex.MALE): List<Illustration> =
        femaleIllustrations[id].takeIf { sex == Sex.FEMALE } ?: illustrations[id].orEmpty()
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

    fun search(query: String, group: String?): List<Muscle> =
        muscles.filter { group == null || belongs(it, group) }.matching(query, { it.name }) { "${it.lat} ${it.nerveText}" }

    fun searchBones(query: String, region: String?): List<Bone> =
        bones.filter { region == null || it.region == region }.matching(query, { it.name }) { b -> "${b.lat} ${b.landmarks} ${b.parts.map { it.name + " " + it.lat }}" }

    fun searchNerves(query: String, region: String?): List<Nerve> =
        nerveList.filter { region == null || it.region == region }.matching(query, { it.name }) { n -> "${n.lat} ${n.motor} ${n.muscles.map { byId.getValue(it).name }}" }

    fun searchVessels(query: String, region: String?): List<Vessel> =
        vessels.filter { region == null || it.region == region }.matching(query, { it.name }) { v -> "${v.lat} ${v.branches} ${v.parts.map { it.name + " " + it.lat }}" }

    fun searchOrgans(query: String, system: String?): List<Organ> =
        organs.filter { system == null || it.region == system }.matching(query, { it.name }) { o -> "${o.lat} ${o.structure} ${o.parts.map { it.name + " " + it.lat }}" }

    fun searchJoints(query: String, region: String?): List<Joint> =
        joints.filter { region == null || it.region == region }.matching(query, { it.name }) { j -> "${j.lat} ${j.structure} ${j.parts.map { it.name + " " + it.lat }}" }

    /**
     * Strony, w których są wszystkie szukane słowa. Najpierw te, gdzie słowo zaczyna wyraz w nazwie, potem w opisie,
     * a na końcu te, gdzie jest w środku wyrazu: „oczna” to także „poboczna”.
     */
    private fun <T> List<T>.matching(query: String, title: (T) -> String, text: (T) -> String): List<T> {
        val words = normalize(query).split(' ').filter { it.isNotEmpty() }
        if (words.isEmpty()) return this
        return mapNotNull { x ->
            val name = normalize(title(x))
            val all = name + " " + normalize(text(x))
            when {
                words.any { it !in all } -> null
                words.all { startsWord(name, it) } -> x to 0
                words.all { startsWord(all, it) } -> x to 1
                else -> x to 2
            }
        }.sortedBy { it.second }.map { it.first }
    }

    private fun startsWord(text: String, word: String): Boolean {
        var at = text.indexOf(word)
        while (at > 0 && text[at - 1].isLetterOrDigit()) at = text.indexOf(word, at + 1)
        return at >= 0
    }

    companion object {
        private val json = Json { ignoreUnknownKeys = true }

        fun parse(content: String, illustrations: String, femaleIllustrations: String): Content {
            val f = json.decodeFromString<ContentFile>(content)
            return Content(
                f.calosc, f.regiony, f.grupy, f.nerwySzersze, f.funkcjePokrewne, f.nerwy, f.funkcje, f.miesnie, json.decodeFromString(illustrations), json.decodeFromString(femaleIllustrations),
                f.dzialyKosci, f.kosci, f.dzialyNerwow, f.opisyNerwow, f.pasma, f.dzialyNaczyn, f.naczynia, f.dzialyNarzadow, f.narzady,
                f.dzialyStawow, f.stawy,
            )
        }

        /** [language] to nazwa pliku z treścią, taka sama jak w zasobach (R.string.language). */
        fun load(context: Context, language: String): Content {
            fun read(name: String) = context.assets.open(name).bufferedReader().use { it.readText() }
            return parse(read("tresc/$language.json"), read("ilustracje.json"), read("ilustracje_k.json"))
        }

        /** Wyszukiwanie bez znaków narodowych: „lopatki” znajduje „łopatki”, a „musculo” „músculo”. */
        fun normalize(s: String): String =
            java.text.Normalizer.normalize(s.lowercase(), java.text.Normalizer.Form.NFD)
                .replace(Regex("\\p{M}+"), "").replace('ł', 'l').replace("ß", "ss").replace('-', ' ')
    }
}
