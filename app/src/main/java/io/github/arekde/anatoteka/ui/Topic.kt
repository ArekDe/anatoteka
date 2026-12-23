package io.github.arekde.anatoteka.ui

import io.github.arekde.anatoteka.data.Content
import io.github.arekde.anatoteka.three.Focus
import io.github.arekde.anatoteka.three.Options

/** Temat strony i widoku 3D: mięsień, kość, nerw albo cały szkielet. */
class Topic(
    /** Adres strony w nawigacji; widok 3D ma ten sam z przedrostkiem „model/”. */
    val route: String,
    val title: String,
    val latin: String,
    val focus: Focus,
    val view: String,
    val options: Options = Options(),
    val note: String = "",
) {
    companion object {
        const val SKELETON = "szkielet/kosci"
        const val ALL_NERVES = "szkielet/nerwy"
        const val ALL_MUSCLES = "szkielet/miesnie"
        fun muscle(id: String) = "miesien/$id"
        fun bone(id: String) = "kosc/$id"
        fun nerve(id: String) = "nerw/$id"

        // Nerwy, które biegną wewnątrz czaszki, kręgosłupa albo miednicy.
        private val HIDDEN = setOf("rdzen", "sromowy", "krotkie_biodra", "pien_wspolczulny", "przeponowy", "splot_ledzwiowy", "splot_krzyzowy")
        private val FROM_BEHIND = setOf(
            "grzbietowy_lopatki", "nadlopatkowy", "piersiowo_grzbietowy", "pachowy", "promieniowy", "miedzykostny_tylny", "rdzen",
            "podpotyliczny", "galezie_tylne", "splot_krzyzowy", "posladkowy_gorny", "posladkowy_dolny", "krotkie_biodra", "skorny_tylny_uda", "kulszowy", "piszczelowy", "strzalkowy_wspolny", "lydkowy",
        )
        private val BONES_FROM_BEHIND = setOf("potyliczna", "lopatka", "krzyzowa", "guziczna", "kregi_szyjne", "kregi_piersiowe", "kregi_ledzwiowe", "krazki", "krag_c1", "krag_c2")
        private val BONES_FROM_SIDE = setOf("skroniowa", "ciemieniowa", "pietowa", "skokowa", "lodkowata", "szescienna", "klinowate", "srodstopie", "paliczki_stopy")

        fun of(content: Content, route: String): Topic? {
            val id = route.substringAfter('/')
            return when (route.substringBefore('/')) {
                "miesien" -> content.muscle(id)?.let { m ->
                    Topic(route, m.name, m.lat, Focus.Muscle(id, m.nerves), content.illustrations(id).firstOrNull { !it.view.startsWith("wnetrze") }?.view ?: "przod", note = m.imageNote)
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
                "szkielet" -> when (route) {
                    ALL_MUSCLES -> Topic(route, content.wholeTitle("miesnie"), "systema musculare", Focus.Skeleton, "przod", Options(muscles = true))
                    ALL_NERVES -> Topic(route, content.wholeTitle("nerwy"), "systema nervosum periphericum", Focus.Skeleton, "przod", Options(nerves = true))
                    else -> Topic(route, content.wholeTitle("kosci"), "systema skeletale", Focus.Skeleton, "przod")
                }
                else -> null
            }
        }
    }
}
