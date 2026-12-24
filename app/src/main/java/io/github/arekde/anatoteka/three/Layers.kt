package io.github.arekde.anatoteka.three

/** Co jest głównym tematem widoku 3D. */
sealed interface Focus {
    data class Muscle(val id: String, val nerves: List<String>) : Focus
    data class Bone(val id: String, val parts: List<String>) : Focus
    data class Nerve(val id: String, val muscles: List<String>) : Focus
    /** [organs] to narządy, przy których biegnie naczynie. [onSurface]: leży na ich powierzchni, więc nie muszą prześwitywać. */
    data class Vessel(val id: String, val parts: List<String>, val organs: List<String> = emptyList(), val onSurface: Boolean = false) : Focus
    data class Organ(val id: String, val parts: List<String>) : Focus
    /**
     * Staw, kaletki, troczki albo powięź. [bones] są pełne, a reszta szkieletu prześwituje; pusty zbiór to cały szkielet.
     * [muscles] leżą pod powięzią albo troczkiem. [fascia]: to powięź, więc sąsiadami są inne powięzie.
     */
    data class Joint(val id: String, val parts: List<String>, val bones: Set<String>, val muscles: Set<String> = emptySet(), val fascia: Boolean = false) : Focus
    data object Skeleton : Focus

    /** Czy temat ma obie strony ciała, a nie tylko prawą. */
    val bothSides: Boolean get() = when (this) {
        Skeleton, is Organ -> true
        is Joint -> parts.any { it.endsWith(Model3D.LEFT) }
        is Vessel -> parts.any { it.endsWith(Model3D.LEFT) }
        else -> false
    }
}

/** Przełączniki widoku. */
data class Options(
    val attachments: Boolean = false,
    val muscles: Boolean = false,
    val nerves: Boolean = false,
    /** Kości poza tematem są przezroczyste. */
    val xray: Boolean = false,
    /** W widoku całego ciała: najbardziej zewnętrzna pokazana warstwa mięśni. 1 = wszystkie, 3 = tylko głębokie. */
    val depth: Int = 1,
    /** Mięśnie i narządy zdjęte pojedynczo, żeby zajrzeć pod spód, w kolejności zdejmowania. */
    val hidden: List<String> = emptyList(),
    val vessels: Boolean = false,
    val organs: Boolean = false,
    val joints: Boolean = false,
    val fasciae: Boolean = false,
)

/** Część wskazana palcem. */
data class Picked(val kind: PartKind, val id: String)

data class Rgb(val r: Float, val g: Float, val b: Float)

class Layer(val part: Part, val color: Rgb, val alpha: Float = 1f, val gloss: Float = 0.05f)

/** Części do narysowania: najpierw pełne, potem przezroczyste. */
class Layers(val solid: List<Layer>, val ghosts: List<Layer>)

// Barwy liniowe, te same co na rysunkach z Blendera.
private val BONE = Rgb(.80f, .72f, .56f)
private val CARTILAGE = Rgb(.58f, .69f, .75f)
private val TOOTH = Rgb(.88f, .86f, .80f)
private val BONE_MARKED = Rgb(.10f, .42f, .46f)
private val MUSCLE = Rgb(.50f, .040f, .032f)
private val EYE = Rgb(.86f, .85f, .82f)
private val FASCIA = Rgb(.60f, .63f, .62f)
private val NEIGHBOUR = Rgb(.42f, .16f, .13f)
private val ORIGIN = Rgb(.72f, .015f, .015f)
private val INSERTION = Rgb(.015f, .11f, .75f)
private val NERVE = Rgb(.90f, .46f, .004f)
private val NERVE_OTHER = Rgb(.72f, .58f, .28f)

private val MUSCLE_MARKED = Rgb(.80f, .30f, .02f)
private val VESSEL_MARKED = Rgb(.95f, .62f, .03f)
private val ORGAN_MARKED = Rgb(.08f, .45f, .50f)
private val PALE = Rgb(.66f, .62f, .60f)

private fun mix(a: Rgb, b: Rgb, t: Float) = Rgb(a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t)
private val Part.ownColor get() = color?.let { Rgb(it[0], it[1], it[2]) } ?: FASCIA

private val Part.boneColor get() = when (tissue) { Tissue.BONE -> BONE; Tissue.CARTILAGE -> CARTILAGE; Tissue.TOOTH -> TOOTH }
private val Part.isEye get() = name == Model3D.EYE

/** Krycie torebek, błon i powięzi: widać i je, i to, co leży pod spodem. */
private const val SEE_THROUGH = 0.42f

/** Sąsiednie mięśnie różnią się odcieniem, bo inaczej zlewałyby się w jedną plamę. Obie strony ciała mają ten sam. */
private fun shade(id: String): Rgb {
    val t = (id.removeSuffix(Model3D.LEFT).hashCode().mod(97)) / 96f
    return Rgb(.38f + .22f * t, .030f + .045f * t, .026f + .030f * t)
}

fun layers(model: Model3D, focus: Focus, o: Options, picked: Picked?): Layers {
    val solid = mutableListOf<Layer>()
    val ghosts = mutableListOf<Layer>()
    fun marked(p: Part) = picked != null && p.kind == picked.kind && p.id == picked.id
    fun backdrop(p: Part) = Layer(p, if (p.isEye) EYE else if (marked(p)) MUSCLE_MARKED else FASCIA, gloss = if (p.isEye) 0.5f else 0.2f)

    fun bones(parts: List<Part>, main: Set<String> = emptySet(), xray: Boolean = o.xray) = parts.forEach { p ->
        when {
            // Pole przyczepu leży często pod pasmem, więc przy przyczepach pasmo prześwituje.
            p.kind == PartKind.BACKDROP -> if (o.attachments && !p.isEye) ghosts += Layer(p, FASCIA, 0.3f, 0.1f) else solid += backdrop(p)
            p.id in main || marked(p) -> solid += Layer(p, BONE_MARKED)
            xray -> ghosts += Layer(p, p.boneColor, 0.14f)
            else -> solid += Layer(p, p.boneColor)
        }
    }
    /** Nerwy spoza tematu są blade, a gdy tematem jest cały szkielet, bledną dopiero po wskazaniu jednego z nich. */
    fun nerves(main: List<String>, others: Boolean) {
        val pale = focus != Focus.Skeleton || picked?.kind == PartKind.NERVE
        val mine = main.flatMap(model::nerve).toSet()
        mine.forEach { solid += Layer(it, NERVE, gloss = 0.1f) }
        // Lewa strona tylko w widoku całego ciała: przy jednym nerwie byłaby powtórzeniem.
        if (others) model.nerves.forEach { if (it !in mine && (focus == Focus.Skeleton || !it.id.endsWith(Model3D.LEFT))) solid += Layer(it, if (pale && !marked(it)) NERVE_OTHER else NERVE, gloss = 0.1f) }
    }
    /** Naczynia spoza tematu są blade. Wskazane jest żółte, żeby było widać, dokąd biegnie. */
    fun vessels(main: List<Part>, others: List<Part>) {
        for (p in main) solid += Layer(p, if (marked(p)) VESSEL_MARKED else p.ownColor, gloss = 0.3f)
        for (p in others) solid += Layer(p, if (marked(p)) VESSEL_MARKED else mix(p.ownColor, PALE, 0.62f), gloss = 0.2f)
    }
    fun organs(parts: List<Part>, transparent: Boolean = false) = parts.forEach { p ->
        val color = if (marked(p)) ORGAN_MARKED else p.ownColor
        if (transparent || p.seeThrough) ghosts += Layer(p, color, if (marked(p)) 0.6f else if (transparent) 0.26f else SEE_THROUGH, 0.1f)
        else solid += Layer(p, color, gloss = 0.25f)
    }
    /** Stawy i powięzie. Te spoza tematu są blade. */
    fun joints(parts: List<Part>, pale: Boolean = false) = parts.filter { it.id !in o.hidden }.forEach { p ->
        val color = if (marked(p)) MUSCLE_MARKED else if (pale) mix(p.ownColor, PALE, 0.6f) else p.ownColor
        if (p.seeThrough) ghosts += Layer(p, color, if (marked(p)) 0.75f else if (pale) 0.2f else SEE_THROUGH, 0.1f)
        else solid += Layer(p, color, gloss = 0.2f)
    }
    fun muscle(id: String, transparent: Boolean) = model.parts(PartKind.MUSCLE, id).forEach {
        if (transparent) ghosts += Layer(it, MUSCLE, if (marked(it)) 0.6f else 0.26f, 0.1f) else solid += Layer(it, MUSCLE, gloss = 0.22f)
    }
    fun body() {
        fun shown(p: Part) = model.depth(p.id) >= o.depth && p.id !in o.hidden
        // Część tła jest też narządem, więzadłem albo powięzią i wtedy może ją już rysować tamta warstwa.
        fun elsewhere(p: Part) = o.organs && model.isOrgan(p) || o.joints && p in model.joints || o.fasciae && p in model.fasciae
        model.backdrop.filter { shown(it) && !elsewhere(it) }.forEach { solid += backdrop(it) }
        model.bodyMuscles.filter(::shown).forEach { solid += Layer(it, if (marked(it)) MUSCLE_MARKED else shade(it.id), gloss = 0.16f) }
    }

    when (focus) {
        is Focus.Muscle -> {
            bones(model.bones(focus.id))
            if (o.nerves) nerves(focus.nerves, others = false)
            if (o.attachments) {
                model.parts(PartKind.ORIGIN, focus.id).forEach { solid += Layer(it, ORIGIN) }
                model.parts(PartKind.INSERTION, focus.id).forEach { solid += Layer(it, INSERTION) }
            }
            muscle(focus.id, transparent = o.attachments || o.nerves)
            if (o.muscles) model.neighbours(focus.id).forEach { ghosts += Layer(it, NEIGHBOUR, if (marked(it)) 0.75f else 0.24f, 0.1f) }
        }
        is Focus.Bone -> bones(model.skeleton, focus.parts.toSet())
        is Focus.Nerve -> {
            bones(model.skeleton)
            nerves(listOf(focus.id), others = o.nerves)
            if (o.muscles) focus.muscles.forEach { muscle(it, transparent = true) }
        }
        is Focus.Vessel -> {
            bones(model.skeleton)
            val main = focus.parts.flatMap(model::vessel)
            vessels(main, if (o.vessels) model.vessels.filter { it !in main } else emptyList())
            if (o.organs) organs(focus.organs.flatMap { model.parts(PartKind.ORGAN, it) }, transparent = !focus.onSurface)
        }
        is Focus.Organ -> {
            bones(model.skeleton)
            val main = focus.parts.flatMap { model.parts(PartKind.ORGAN, it) }
            organs(main.filter { it.id !in o.hidden })
            if (o.vessels) vessels(model.near(main, model.vessels), emptyList())
            if (o.organs) organs(model.near(main, model.organs), transparent = true)
        }
        is Focus.Joint -> {
            val (own, rest) = model.skeleton.partition { focus.bones.isEmpty() || it.id in focus.bones }
            bones(own)
            bones(rest, xray = true)
            val main = focus.parts.flatMap(model::joint)
            joints(main)
            if (o.joints) joints(model.near(main, model.joints), pale = true)
            if (o.fasciae) joints(model.near(main, model.fasciae), pale = true)
            if (o.muscles) {
                val muscles = (if (focus.bothSides) model.bodyMuscles else model.muscles).filter { it.id !in o.hidden }
                if (focus.muscles.isEmpty()) model.near(main, muscles).forEach { ghosts += Layer(it, NEIGHBOUR, if (marked(it)) 0.75f else 0.24f, 0.1f) }
                else muscles.filter { it.name in focus.muscles }.forEach { solid += Layer(it, if (marked(it)) MUSCLE_MARKED else shade(it.id), gloss = 0.16f) }
            }
        }
        Focus.Skeleton -> {
            bones(model.skeleton)
            if (o.nerves) nerves(emptyList(), others = true)
            if (o.vessels) vessels(model.vessels, emptyList())
            if (o.organs) organs(model.organs.filter { it.id !in o.hidden })
            if (o.joints) joints(model.joints)
            if (o.fasciae) joints(model.fasciae)
            if (o.muscles) body()
        }
    }
    return Layers(solid, ghosts)
}

/** Część modelu, na którą trzeba skierować kamerę. */
fun Model3D.bounds(focus: Focus): Box = Box.around(
    when (focus) {
        // Razem z przyczepami, bo naprężacz powięzi szerokiej kończy się pasmem daleko od brzuśca.
        is Focus.Muscle -> listOf(PartKind.MUSCLE, PartKind.ORIGIN, PartKind.INSERTION).flatMap { parts(it, focus.id) }
        is Focus.Bone -> focus.parts.flatMap { parts(PartKind.BONE, it) }
        is Focus.Nerve -> nerve(focus.id)
        is Focus.Vessel -> focus.parts.flatMap(::vessel)
        is Focus.Organ -> focus.parts.flatMap { parts(PartKind.ORGAN, it) }
        is Focus.Joint -> focus.parts.flatMap(::joint)
        Focus.Skeleton -> skeleton
    },
)

/**
 * Część pod palcem. Nerwy i naczynia są cienkie, więc wystarczy trafić obok nich ([touchPx]). Więzadło, które widać przez
 * torebkę albo mięsień, ma przed nimi pierwszeństwo, a przezroczyste kości liczą się dopiero wtedy, gdy palec nie trafił w nic innego.
 */
fun Model3D.pick(layers: Layers, camera: Camera, px: Float, py: Float, width: Int, height: Int, touchPx: Float): Picked? {
    val eye = camera.eye
    val dir = camera.ray(px, py, width, height)
    val shown = layers.solid.filter { it.part.kind != PartKind.ORIGIN && it.part.kind != PartKind.INSERTION }
    val wall = nearest(eye, dir, shown.map { it.part })
    fun thin(p: Part) = p.kind == PartKind.NERVE || p.kind.isVessel
    if (wall != null && thin(wall.first)) return Picked(wall.first.kind, wall.first.id)
    // Nerw albo naczynie za pełną kością lub mięśniem nie powinny się wybierać.
    val depth = wall?.second?.let { t -> -(dir[0] * camera.back[0] + dir[1] * camera.back[1] + dir[2] * camera.back[2]) * t } ?: Float.MAX_VALUE
    nearestVertex(
        layers.solid.filter { thin(it.part) }.map { it.part },
        camera.matrix(width.toFloat() / height), px, py, width, height, touchPx, depth + 0.004f,
    )?.let { return Picked(it.kind, it.id) }

    if (wall != null && (wall.first.kind == PartKind.JOINT || wall.first.kind == PartKind.FASCIA)) return Picked(wall.first.kind, wall.first.id)
    val (bones, others) = layers.ghosts.map { it.part }.filter { it.kind != PartKind.BACKDROP }.partition { it.kind == PartKind.BONE }
    val hit = listOfNotNull(wall, nearest(eye, dir, others)).minByOrNull { it.second } ?: nearest(eye, dir, bones)
    return hit?.first?.let { Picked(it.kind, it.id) }
}
