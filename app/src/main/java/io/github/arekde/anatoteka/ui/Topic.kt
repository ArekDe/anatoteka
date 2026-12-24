package io.github.arekde.anatoteka.ui

import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Model3D.Companion.LEFT
import io.github.arekde.anatoteka.three.Options
import io.github.arekde.anatoteka.three.Sex
import io.github.arekde.anatoteka.three.Variant

/** Temat strony i widoku 3D: mięsień, kość, staw, nerw, naczynie, narząd albo całe ciało. */
class Topic(
    /** Adres strony w nawigacji; widok 3D ma ten sam z przedrostkiem „model/”. */
    val route: String,
    val title: String,
    val latin: String,
    val focus: Focus,
    val view: String,
    val options: Options = Options(),
    val note: String = "",
    /** Płeć, w której występuje temat. Null, gdy w obu. */
    val only: Sex? = null,
) {
    fun variant(chosen: Variant): Variant = if (only == null) chosen else chosen.copy(sex = only)

    companion object {
        const val SKELETON = "szkielet/kosci"
        const val ALL_NERVES = "szkielet/nerwy"
        const val ALL_MUSCLES = "szkielet/miesnie"
        const val ALL_VESSELS = "szkielet/naczynia"
        const val ALL_ORGANS = "szkielet/narzady"
        const val ALL_JOINTS = "szkielet/stawy"
        fun muscle(id: String) = "miesien/$id"
        fun bone(id: String) = "kosc/$id"
        fun nerve(id: String) = "nerw/$id"
        fun vessel(id: String) = "naczynie/$id"
        fun organ(id: String) = "narzad/$id"
        fun joint(id: String) = "staw/$id"

        // Nerwy, które biegną wewnątrz czaszki, kręgosłupa albo miednicy.
        private val HIDDEN = setOf("rdzen", "sromowy", "krotkie_biodra", "pien_wspolczulny", "przeponowy", "splot_ledzwiowy", "splot_krzyzowy")
        private val FROM_BEHIND = setOf(
            "grzbietowy_lopatki", "nadlopatkowy", "piersiowo_grzbietowy", "pachowy", "promieniowy", "miedzykostny_tylny", "rdzen",
            "podpotyliczny", "galezie_tylne", "splot_krzyzowy", "posladkowy_gorny", "posladkowy_dolny", "krotkie_biodra", "skorny_tylny_uda", "kulszowy", "piszczelowy", "strzalkowy_wspolny", "lydkowy",
        )
        private val BONES_FROM_BEHIND = setOf("potyliczna", "lopatka", "krzyzowa", "guziczna", "kregi_szyjne", "kregi_piersiowe", "kregi_ledzwiowe", "krazki", "krag_c1", "krag_c2")
        private val BONES_FROM_SIDE = setOf("skroniowa", "ciemieniowa", "pietowa", "skokowa", "lodkowata", "szescienna", "klinowate", "srodstopie", "paliczki_stopy")

        private val VESSELS_FROM_BEHIND = setOf("podkolanowa", "piszczelowa_tylna", "glebokie_goleni", "zatoki_opony")
        private val VESSELS_FROM_SIDE = setOf("szyjna_zewnetrzna", "szyjna_wewnetrzna", "szyjna_wewnetrzna_z", "szyjna_zewnetrzna_z", "kregowa", "mozgu")
        private val VESSELS_FROM_WITHIN = setOf("powierzchowne_dolnej")
        // W kończynach wystarczy jedna strona. W tułowiu i głowie naczynia obu stron tworzą całość, a często się różnią.
        private val ONE_SIDED = setOf("t_gorna", "t_dolna", "z_konczyny")
        private val BOTH_SIDES = setOf("biodrowe", "biodrowa_wewnetrzna", "biodrowe_z")
        private val ORGANS_FROM_SIDE = setOf("mozg", "pien_mozgu", "miedzymozgowie", "przysadka", "jezyk", "slinianki", "macica", "pecherz", "prostata", "nasieniowody")
        private val ORGANS_FROM_BEHIND = setOf("mozdzek", "przytarczyce")
        private val ORGANS_AT_ANGLE = mapOf(
            "jama_nosowa" to "35,8", "komory_mozgu" to "60,12", "opony" to "60,12", "jadra_nerwow" to "150,8", "rdzen_drogi" to "20,50", "oko" to "30,8", "ucho" to "350,8", "gardlo" to "140,8",
        )
        // Drobne albo ukryte narządy: bez otoczenia nie widać, gdzie leżą.
        private val ORGANS_WITH_NEIGHBOURS = setOf("przytarczyce", "jadra_nerwow", "komory_mozgu")
        private val ORGANS_ONE_SIDED = setOf("oko", "aparat_lzowy", "ucho")

        fun of(content: Content, route: String): Topic? {
            val id = route.substringAfter('/')
            return when (route.substringBefore('/')) {
                "miesien" -> content.muscle(id)?.let { m ->
                    Topic(route, m.name, m.lat, Focus.Muscle(id, m.nerves), content.illustrations(id).firstOrNull { !it.view.startsWith("wnetrze") }?.view ?: "przod", note = m.imageNote, only = m.only)
                }
                "kosc" -> content.bone(id)?.let { b ->
                    val view = when (id) { in BONES_FROM_BEHIND -> "tyl"; in BONES_FROM_SIDE -> "bok"; else -> "przod" }
                    Topic(route, b.name, b.lat, Focus.Bone(id, b.parts.map { it.id }), view, Options(xray = true))
                }
                "nerw" -> content.nerve(id)?.let { n ->
                    val cranial = n.region == "czaszkowe" && id != "dodatkowy"
                    val view = if (id in FROM_BEHIND) "tyl" else if (cranial || id == "splot_szyjny") "bok" else "przod"
                    Topic(route, n.name, n.lat, Focus.Nerve(id, n.muscles), view, Options(xray = cranial || id in HIDDEN), n.modelNote)
                }
                "naczynie" -> content.vessel(id)?.let { v ->
                    val view = when (id) { in VESSELS_FROM_BEHIND -> "tyl"; in VESSELS_FROM_SIDE -> "bok"; in VESSELS_FROM_WITHIN -> "przysrodek"; else -> "przod" }
                    val sides = if (v.region in ONE_SIDED && id !in BOTH_SIDES) v.parts.map { it.id } else v.parts.flatMap { listOf(it.id, it.id + LEFT) }
                    val organs = v.organs.flatMap { listOf(it, it + LEFT) }
                    Topic(route, v.name, v.lat, Focus.Vessel(id, sides, organs, onSurface = id == "wiencowe"), view, Options(xray = true, organs = organs.isNotEmpty()))
                }
                "narzad" -> content.organ(id)?.let { o ->
                    val view = when (id) { in ORGANS_FROM_BEHIND -> "tyl"; in ORGANS_FROM_SIDE -> "bok"; else -> ORGANS_AT_ANGLE[id] ?: "przod" }
                    val sides = if (id in ORGANS_ONE_SIDED) o.parts.map { it.id } else o.parts.flatMap { listOf(it.id, it.id + LEFT) }
                    Topic(route, o.name, o.lat, Focus.Organ(id, sides), view, Options(xray = true, organs = id in ORGANS_WITH_NEIGHBOURS), only = o.only)
                }
                "staw" -> content.joint(id)?.let { j ->
                    fun sides(ids: List<String>) = if (j.bothSides) ids.flatMap { listOf(it, it + LEFT) } else ids
                    val focus = Focus.Joint(id, sides(j.parts.map { it.id }), sides(j.bones).toSet(), j.muscles.toSet(), j.isFascia)
                    // Powięź bez mięśni pod spodem ledwo widać.
                    Topic(route, j.name, j.lat, focus, j.view, Options(xray = j.xray, muscles = j.isFascia))
                }
                "szkielet" -> when (route) {
                    ALL_MUSCLES -> Topic(route, content.wholeTitle("miesnie"), "systema musculare", Focus.Skeleton, "przod", Options(muscles = true))
                    ALL_VESSELS -> Topic(route, content.wholeTitle("naczynia"), "systema cardiovasculare", Focus.Skeleton, "przod", Options(vessels = true, xray = true))
                    ALL_JOINTS -> Topic(route, content.wholeTitle("stawy"), "systema articulare", Focus.Skeleton, "przod", Options(joints = true))
                    ALL_ORGANS -> Topic(route, content.wholeTitle("narzady"), "viscera", Focus.Skeleton, "przod", Options(organs = true, xray = true))
                    ALL_NERVES -> Topic(route, content.wholeTitle("nerwy"), "systema nervosum periphericum", Focus.Skeleton, "przod", Options(nerves = true))
                    else -> Topic(route, content.wholeTitle("kosci"), "systema skeletale", Focus.Skeleton, "przod")
                }
                else -> null
            }
        }
    }
}
