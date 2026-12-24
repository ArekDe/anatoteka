package io.github.arekde.anatoteka.three

import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan

private fun rad(deg: Float) = Math.toRadians(deg.toDouble()).toFloat()

private fun cross(a: FloatArray, b: FloatArray) =
    floatArrayOf(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

private fun dot(a: FloatArray, b: FloatArray) = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

/** Odległość do trójkąta (Möller–Trumbore) albo MAX_VALUE. Trafia z obu stron powierzchni. */
fun rayTriangle(o: FloatArray, d: FloatArray, v: FloatArray): Float {
    val e1x = v[3] - v[0]; val e1y = v[4] - v[1]; val e1z = v[5] - v[2]
    val e2x = v[6] - v[0]; val e2y = v[7] - v[1]; val e2z = v[8] - v[2]
    val px = d[1] * e2z - d[2] * e2y; val py = d[2] * e2x - d[0] * e2z; val pz = d[0] * e2y - d[1] * e2x
    val det = e1x * px + e1y * py + e1z * pz
    if (abs(det) < 1e-14f) return Float.MAX_VALUE
    val tx = o[0] - v[0]; val ty = o[1] - v[1]; val tz = o[2] - v[2]
    val u = (tx * px + ty * py + tz * pz) / det
    if (u < 0 || u > 1) return Float.MAX_VALUE
    val qx = ty * e1z - tz * e1y; val qy = tz * e1x - tx * e1z; val qz = tx * e1y - ty * e1x
    val w = (d[0] * qx + d[1] * qy + d[2] * qz) / det
    if (w < 0 || u + w > 1) return Float.MAX_VALUE
    val t = (e2x * qx + e2y * qy + e2z * qz) / det
    return if (t > 0) t else Float.MAX_VALUE
}

/**
 * Kamera krążąca wokół punktu. Osie modelu: x w lewo pacjenta, y do tyłu, z w górę (metry).
 * yaw: 0 = przód, 90 = bok (prawy), 180 = tył, 270 = strona przyśrodkowa.
 */
data class Camera(
    val yaw: Float,
    val pitch: Float,
    val distance: Float,
    val x: Float,
    val y: Float,
    val z: Float,
) {
    /** Od celu do kamery. */
    val back: FloatArray
        get() = floatArrayOf(-sin(rad(yaw)) * cos(rad(pitch)), -cos(rad(yaw)) * cos(rad(pitch)), sin(rad(pitch)))
    val right: FloatArray get() = floatArrayOf(cos(rad(yaw)), -sin(rad(yaw)), 0f)
    val up: FloatArray get() = cross(back, right)
    val eye: FloatArray get() = back.let { floatArrayOf(x + it[0] * distance, y + it[1] * distance, z + it[2] * distance) }

    /** Kamera skierowana na to samo miejsce ciała w innym modelu, np. po zmianie męskiego na żeński. */
    fun follow(from: Model3D, to: Model3D): Camera {
        val at = floatArrayOf(x, y, z)
        val bone = from.skeleton.minWith(compareBy({ it.distance(at) }, { abs(it.size[0] * it.size[1] * it.size[2]) }))
        val same = to.parts(PartKind.BONE, bone.id).firstOrNull() ?: return this
        val (nx, ny, nz) = List(3) { a -> same.lo[a] + (at[a] - bone.lo[a]) / bone.size[a] * same.size[a] }
        return copy(x = nx, y = ny, z = nz)
    }

    fun rotate(dxPx: Float, dyPx: Float, density: Float): Camera =
        copy(yaw = (yaw + dxPx / density * 0.45f).mod(360f), pitch = (pitch + dyPx / density * 0.45f).coerceIn(-88f, 88f))

    fun zoom(factor: Float, limits: ClosedFloatingPointRange<Float>): Camera = copy(distance = (distance / factor).coerceIn(limits))

    fun pan(dxPx: Float, dyPx: Float, heightPx: Int): Camera {
        val s = 2 * distance * tan(rad(FOV / 2)) / heightPx
        val r = right
        val u = up
        return copy(
            x = x - r[0] * dxPx * s + u[0] * dyPx * s,
            y = y - r[1] * dxPx * s + u[1] * dyPx * s,
            z = z - r[2] * dxPx * s + u[2] * dyPx * s,
        )
    }

    /** Macierz widoku i rzutu (kolumnami, jak w OpenGL). */
    fun matrix(aspect: Float): FloatArray {
        val f = 1 / tan(rad(FOV / 2))
        val near = max(0.02f, distance - 1.4f)
        val far = distance + 1.6f
        val rows = arrayOf(right, up, back)
        val e = eye
        val t = FloatArray(3) { -dot(rows[it], e) }
        val a = (far + near) / (near - far)
        val b = 2 * far * near / (near - far)
        val m = FloatArray(16)
        for (c in 0..3) {
            fun view(r: Int) = if (c < 3) rows[r][c] else t[r]
            m[c * 4] = f / aspect * view(0)
            m[c * 4 + 1] = f * view(1)
            m[c * 4 + 2] = a * view(2) + if (c == 3) b else 0f
            m[c * 4 + 3] = -view(2)
        }
        return m
    }

    /** Obrót świata do układu kamery, do liczenia światła. */
    fun rotation(): FloatArray {
        val r = right; val u = up; val b = back
        return floatArrayOf(r[0], u[0], b[0], r[1], u[1], b[1], r[2], u[2], b[2])
    }

    /** Kierunek promienia przez punkt ekranu. */
    fun ray(px: Float, py: Float, width: Int, height: Int): FloatArray {
        val h = tan(rad(FOV / 2))
        val sx = (2 * px / width - 1) * h * width / height
        val sy = (1 - 2 * py / height) * h
        val r = right; val u = up; val b = back
        val d = FloatArray(3) { r[it] * sx + u[it] * sy - b[it] }
        val n = sqrt(dot(d, d))
        return FloatArray(3) { d[it] / n }
    }

    companion object {
        const val FOV = 26f

        /** Kadr, w którym mięsień mieści się przy każdym obrocie wokół osi pionowej. */
        fun framing(box: Box, view: String, aspect: Float): Camera {
            val h = tan(rad(FOV / 2))
            val wide = hypot(box.extent(0), box.extent(1))
            val fit = max(max(box.extent(2), 0.04f) / 2 / h, wide / 2 / (h * aspect))
            val c = box.center
            val (yaw, pitch) = direction(view)
            return Camera(yaw, pitch, fit * 1.18f + wide / 2, c[0], c[1], c[2])
        }

        /** Obrót i pochylenie dla ujęcia o takiej samej nazwie jak na rysunkach albo podanego wprost, np. „325,12”. */
        private fun direction(view: String): Pair<Float, Float> = when (view) {
            "tyl" -> 180f to 4f
            "bok" -> 90f to 4f
            "przysrodek" -> 270f to 4f
            "gora" -> 164f to 70f
            "z_gory" -> 0f to 63f
            "dol" -> 8f to -36f
            "z_dolu" -> 0f to -71f
            "podeszwa" -> 0f to -83f
            else -> if (',' in view) view.split(',').map(String::toFloat).let { (yaw, pitch) -> yaw to pitch } else 0f to 4f
        }

        /** Najkrótsza droga między ujęciami. */
        fun lerp(a: Camera, b: Camera, t: Float): Camera {
            val turn = ((b.yaw - a.yaw + 540f).mod(360f)) - 180f
            fun mix(p: Float, q: Float) = p + (q - p) * t
            return Camera(
                (a.yaw + turn * t).mod(360f), mix(a.pitch, b.pitch), mix(a.distance, b.distance), mix(a.x, b.x), mix(a.y, b.y), mix(a.z, b.z),
            )
        }
    }
}
