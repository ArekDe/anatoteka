package io.github.arekde.anatoteka.three

/** Co jest głównym tematem widoku 3D. */
sealed interface Focus {
    data class Muscle(val id: String, val nerves: List<String>) : Focus
    data class Bone(val id: String, val parts: List<String>) : Focus
    data class Nerve(val id: String, val muscles: List<String>) : Focus
    data object Skeleton : Focus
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
    /** Mięśnie zdjęte pojedynczo, żeby zajrzeć pod spód, w kolejności zdejmowania. */
    val hidden: List<String> = emptyList(),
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

private val Part.boneColor get() = when (tissue) { Tissue.BONE -> BONE; Tissue.CARTILAGE -> CARTILAGE; Tissue.TOOTH -> TOOTH }
private val Part.isEye get() = id.removeSuffix(Model3D.LEFT) == Model3D.EYE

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

    fun bones(parts: List<Part>, main: Set<String> = emptySet()) = parts.forEach { p ->
        when {
            // Pole przyczepu leży często pod pasmem, więc przy przyczepach pasmo prześwituje.
            p.kind == PartKind.BACKDROP -> if (o.attachments && !p.isEye) ghosts += Layer(p, FASCIA, 0.3f, 0.1f) else solid += backdrop(p)
            p.id in main || marked(p) -> solid += Layer(p, BONE_MARKED)
            o.xray -> ghosts += Layer(p, p.boneColor, 0.14f)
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
    fun muscle(id: String, transparent: Boolean) = model.parts(PartKind.MUSCLE, id).forEach {
        if (transparent) ghosts += Layer(it, MUSCLE, if (marked(it)) 0.6f else 0.26f, 0.1f) else solid += Layer(it, MUSCLE, gloss = 0.22f)
    }
    fun body() {
        fun shown(p: Part) = model.depth(p.id) >= o.depth && p.id !in o.hidden
        model.backdrop.filter(::shown).forEach { solid += backdrop(it) }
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
        Focus.Skeleton -> {
            bones(model.skeleton)
            if (o.nerves) nerves(emptyList(), others = true)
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
        Focus.Skeleton -> skeleton
    },
)

/**
 * Część pod palcem. Nerwy są cienkie, więc wystarczy trafić obok nich ([touchPx]), a przezroczyste kości
 * liczą się dopiero wtedy, gdy palec nie trafił w nic innego.
 */
fun Model3D.pick(layers: Layers, camera: Camera, px: Float, py: Float, width: Int, height: Int, touchPx: Float): Picked? {
    val eye = camera.eye
    val dir = camera.ray(px, py, width, height)
    val shown = layers.solid.filter { it.part.kind != PartKind.NERVE && it.part.kind != PartKind.ORIGIN && it.part.kind != PartKind.INSERTION }
    val wall = nearest(eye, dir, shown.map { it.part })
    // Nerw schowany za pełną kością albo mięśniem nie powinien się wybierać.
    val depth = wall?.second?.let { t -> -(dir[0] * camera.back[0] + dir[1] * camera.back[1] + dir[2] * camera.back[2]) * t } ?: Float.MAX_VALUE
    nearestVertex(
        layers.solid.filter { it.part.kind == PartKind.NERVE }.map { it.part },
        camera.matrix(width.toFloat() / height), px, py, width, height, touchPx, depth + 0.004f,
    )?.let { return Picked(it.kind, it.id) }

    val muscle = nearest(eye, dir, layers.ghosts.filter { it.part.kind == PartKind.MUSCLE }.map { it.part })
    val hit = listOfNotNull(wall, muscle).minByOrNull { it.second }
        ?: nearest(eye, dir, layers.ghosts.filter { it.part.kind == PartKind.BONE }.map { it.part })
    return hit?.first?.let { Picked(it.kind, it.id) }
}
