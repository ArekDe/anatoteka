package io.github.arekde.anatoteka.three

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.opengl.GLES30.*
import java.nio.ByteBuffer
import kotlin.math.abs

class Scene(val camera: Camera, val layers: Layers, val background: Rgb = Rgb(1f, 1f, 1f))

/** Powierzchnia kości z ilustracje/tekstura_kosci.py. Kanał alfa to otworki w kości, a nie przezroczystość. */
fun boneTexture(context: Context): Bitmap = context.assets.open("model/kosc.webp").use {
    BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inPremultiplied = false })!!
}

/** Rysuje [Scene]. Wszystkie metody wołaj z wątku, na którym utworzono [Egl]. */
class Renderer(model: Model3D, bone: Bitmap) {
    private val program = link()
    /** Kierunek do kamery w rysowanej klatce. */
    private var back = FloatArray(3)
    private val vao: Int
    private val uMvp = uniform("uMvp")
    private val uRot = uniform("uRot")
    private val uLo = uniform("uLo")
    private val uSize = uniform("uSize")
    private val uColor = uniform("uColor")
    private val uGloss = uniform("uGloss")
    private val uMirror = uniform("uMirror")
    private val uGrain = uniform("uGrain")
    private val uLift = uniform("uLift")

    init {
        val ids = IntArray(3)
        glGenVertexArrays(1, ids, 0)
        glGenBuffers(2, ids, 1)
        vao = ids[0]
        glBindVertexArray(vao)
        glBindBuffer(GL_ARRAY_BUFFER, ids[1])
        glBufferData(GL_ARRAY_BUFFER, model.vertices.capacity(), model.vertices.duplicate().rewind(), GL_STATIC_DRAW)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ids[2])
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, model.indices.capacity(), model.indices.duplicate().rewind(), GL_STATIC_DRAW)
        for (i in 0..2) glEnableVertexAttribArray(i)
        glGenTextures(1, ids, 0)
        glBindTexture(GL_TEXTURE_2D, ids[0])
        val pixels = ByteBuffer.allocateDirect(bone.byteCount)
        bone.copyPixelsToBuffer(pixels)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, bone.width, bone.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, pixels.rewind())
        glGenerateMipmap(GL_TEXTURE_2D)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    }

    fun draw(s: Scene, width: Int, height: Int) {
        glViewport(0, 0, width, height)
        glClearColor(s.background.r, s.background.g, s.background.b, 1f)
        glDepthMask(true)
        glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_POLYGON_OFFSET_FILL)
        glDisable(GL_BLEND)
        glUseProgram(program)
        glBindVertexArray(vao)
        val mvp = s.camera.matrix(width.toFloat() / height)
        glUniformMatrix4fv(uMvp, 1, false, mvp, 0)
        glUniformMatrix3fv(uRot, 1, false, s.camera.rotation(), 0)
        back = s.camera.back

        val solid = s.layers.solid.filter { visible(it.part, mvp) }
        solid.forEach(::drawSolid)
        // Najpierw sama głębia, potem kolor: widać tylko wierzchnią warstwę, bez prześwitujących ścian w środku.
        // Kości, stawy i reszta osobno, żeby jedna przezroczysta grupa nie zasłaniała drugiej.
        val ghosts = s.layers.ghosts.filter { visible(it.part, mvp) }.groupBy {
            when (it.part.kind) { PartKind.BONE -> 0; PartKind.JOINT, PartKind.FASCIA -> 1; else -> 2 }
        }
        ghosts.toSortedMap().values.forEachIndexed { i, group ->
            glColorMask(false, false, false, false)
            if (i > 0) { // głębia poprzedniej grupy znika, a zostaje głębia pełnych części
                glClear(GL_DEPTH_BUFFER_BIT)
                solid.forEach(::drawSolid)
            }
            group.forEach(::draw)
            glColorMask(true, true, true, true)
            glEnable(GL_BLEND)
            glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(false)
            group.forEach(::draw)
            glDepthMask(true)
            glDisable(GL_BLEND)
        }
    }

    /** Kości lekko w głąb, przyczepy lekko ku kamerze: inaczej pola migoczą na powierzchni kości. */
    private fun drawSolid(l: Layer) {
        when (l.part.kind) {
            PartKind.BONE -> glPolygonOffset(1f, 2f)
            PartKind.ORIGIN, PartKind.INSERTION -> glPolygonOffset(-1f, -4f)
            else -> glPolygonOffset(0f, 0f)
        }
        draw(l)
        glPolygonOffset(0f, 0f)
    }

    /** Czy pudełko części choć trochę zachodzi na kadr. */
    private fun visible(p: Part, m: FloatArray): Boolean {
        val out = IntArray(6)
        for (i in 0..7) {
            val x = p.lo[0] + if (i and 1 == 0) 0f else p.size[0]
            val y = p.lo[1] + if (i and 2 == 0) 0f else p.size[1]
            val z = p.lo[2] + if (i and 4 == 0) 0f else p.size[2]
            val w = m[3] * x + m[7] * y + m[11] * z + m[15]
            for (a in 0..2) {
                val c = m[a] * x + m[4 + a] * y + m[8 + a] * z + m[12 + a]
                if (c < -w) out[a * 2]++
                if (c > w) out[a * 2 + 1]++
            }
        }
        return out.none { it == 8 }
    }

    private fun draw(l: Layer) {
        val p = l.part
        glUniform3fv(uLo, 1, p.lo, 0)
        glUniform3fv(uSize, 1, p.size, 0)
        glUniform4f(uColor, l.color.r, l.color.g, l.color.b, l.alpha)
        glUniform1f(uGloss, l.gloss)
        glUniform1i(uMirror, if (p.mirrored) 1 else 0) // odbicie zmienia kierunek obiegu trójkątów
        // Powięź leży tuż nad mięśniem, a pochewka nad ścięgnem, więc po uproszczeniu siatek mięsień miejscami by przez nie przebijał.
        val lift = when (p.kind) { PartKind.FASCIA -> 0.0025f; PartKind.JOINT -> 0.0015f; else -> 0f }
        glUniform3f(uLift, back[0] * lift, back[1] * lift, back[2] * lift)
        // Kierunek włókien kości: jej najdłuższa oś. Reszta ciała ma gładką powierzchnię.
        glUniform1i(uGrain, if (p.kind == PartKind.BONE && p.tissue == Tissue.BONE) (0..2).maxBy { abs(p.size[it]) } else -1)
        // Indeksy części liczą się od jej pierwszego wierzchołka, więc przesuwamy początek danych.
        val at = p.firstVertex * Model3D.VERTEX_BYTES
        glVertexAttribPointer(0, 3, GL_UNSIGNED_SHORT, true, Model3D.VERTEX_BYTES, at)
        glVertexAttribPointer(1, 2, GL_UNSIGNED_BYTE, true, Model3D.VERTEX_BYTES, at + 6)
        glVertexAttribPointer(2, 4, GL_BYTE, true, Model3D.VERTEX_BYTES, at + 8)
        glDrawElements(GL_TRIANGLES, p.indexCount, GL_UNSIGNED_SHORT, p.firstIndex * 2)
    }

    private fun uniform(name: String) = glGetUniformLocation(program, name)

    private fun link(): Int {
        val p = glCreateProgram()
        for ((type, source) in listOf(GL_VERTEX_SHADER to VERTEX, GL_FRAGMENT_SHADER to FRAGMENT)) {
            val s = glCreateShader(type)
            glShaderSource(s, source)
            glCompileShader(s)
            val ok = IntArray(1)
            glGetShaderiv(s, GL_COMPILE_STATUS, ok, 0)
            check(ok[0] == GL_TRUE) { "Shader: ${glGetShaderInfoLog(s)}" }
            glAttachShader(p, s)
        }
        glLinkProgram(p)
        val ok = IntArray(1)
        glGetProgramiv(p, GL_LINK_STATUS, ok, 0)
        check(ok[0] == GL_TRUE) { "Shader: ${glGetProgramInfoLog(p)}" }
        return p
    }

    private companion object {
        const val VERTEX = """#version 300 es
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec2 aShade;
layout(location = 2) in vec4 aNormal;
uniform mat4 uMvp;
uniform vec3 uLo, uSize, uLift;
out vec3 vPos, vNormal, vShade;
void main() {
    vPos = uLo + aPos * uSize;
    gl_Position = uMvp * vec4(vPos, 1.0);
    // Sama głębia jest przesunięta ku kamerze; miejsce na ekranie się nie zmienia.
    vec4 lifted = uMvp * vec4(vPos + uLift, 1.0);
    gl_Position.z = lifted.z / lifted.w * gl_Position.w;
    vNormal = uSize.x < 0.0 ? vec3(-aNormal.x, aNormal.yz) : aNormal.xyz;
    // Zaciemnienie, krzywizna (rowki dodatnie, grzbiety ujemne) i gąbczastość kości.
    vShade = vec3(aShade.x, aShade.y * 2.0 - 1.0, aNormal.w);
}"""
        const val FRAGMENT = """#version 300 es
precision highp float;
in vec3 vPos, vNormal, vShade;
uniform mat3 uRot;
uniform vec4 uColor;
uniform float uGloss;
uniform bool uMirror;
uniform int uGrain;
uniform sampler2D uBone;
out vec4 color;
// Tekstura rzutowana z trzech stron, więc siatka nie potrzebuje współrzędnych.
vec4 bone(vec3 p, vec3 w, out vec3 tilt) {
    vec4 x = texture(uBone, p.yz), y = texture(uBone, p.xz), z = texture(uBone, p.xy);
    vec2 a = x.xy * 2.0 - 1.0, b = y.xy * 2.0 - 1.0, c = z.xy * 2.0 - 1.0;
    tilt = w.x * vec3(0.0, a) + w.y * vec3(b.x, 0.0, b.y) + w.z * vec3(c, 0.0);
    return x * w.x + y * w.y + z * w.z;
}
void main() {
    vec3 n = normalize(vNormal);
    if (gl_FrontFacing == uMirror) n = -n;
    vec3 base = uColor.rgb;
    float gloss = uGloss;
    if (uGrain >= 0) {
        // Włókna biegną wzdłuż kości: jej najdłuższa oś staje się pionem tekstury.
        vec3 p = vPos * 31.25;
        if (uGrain == 0) { p = p.yzx; n = n.yzx; } else if (uGrain == 1) { p = p.zxy; n = n.zxy; }
        vec3 w = pow(abs(n), vec3(5.0));
        w /= w.x + w.y + w.z;
        vec3 tilt, unused;
        vec4 fine = bone(p, w, tilt);
        float stain = bone(p * 0.19 + 0.37, w, unused).b;
        float spongy = vShade.z;
        // Ilość otworków zmienia się razem z przebarwieniami, żeby nie było widać powtarzania tekstury.
        float open = clamp(spongy * (3.0 * stain - 0.5), 0.0, 0.8);
        float pore = smoothstep(1.0 - open, 1.45 - open, fine.a);
        float tone = clamp(0.30 - 1.5 * (stain - 0.5) - 0.9 * (fine.b - 0.5), 0.0, 1.0);
        base *= mix(vec3(1.05, 1.04, 1.02), vec3(0.80, 0.68, 0.50), tone);
        base *= mix(vec3(1.0), vec3(0.95, 0.88, 0.78), spongy);
        base *= mix(vec3(1.0), vec3(0.60, 0.43, 0.27), 0.62 * max(vShade.y, 0.0));
        base *= 1.0 + 0.13 * max(-vShade.y, 0.0);
        base *= mix(vec3(0.80, 0.64, 0.48), vec3(1.0), smoothstep(0.05, 0.70, vShade.x));
        base *= mix(vec3(1.0), vec3(0.42, 0.29, 0.19), 0.68 * pore);
        n = normalize(n + tilt * (0.34 + 0.40 * spongy));
        if (uGrain == 0) n = n.zxy; else if (uGrain == 1) n = n.yzx;
        gloss *= (1.35 - spongy) * (1.0 - pore) * (0.7 + 0.6 * fine.b);
    }
    n = uRot * n;
    vec3 key = normalize(vec3(-0.55, 0.75, 0.80));
    vec3 fill = normalize(vec3(0.85, 0.10, 0.60));
    float ao = mix(0.35, 1.0, vShade.x);
    float ambient = mix(0.26, 0.46, n.y * 0.5 + 0.5) * ao;
    float light = ambient + 0.80 * max(dot(n, key), 0.0) * mix(0.7, 1.0, ao) + 0.24 * max(dot(n, fill), 0.0) * ao;
    float shine = gloss * pow(max(dot(n, normalize(key + vec3(0.0, 0.0, 1.0))), 0.0), 36.0) * ao;
    // Przezroczyste mięśnie są mocniej kryte na krawędziach, dzięki czemu widać, gdzie kończy się każdy z nich.
    float rim = 1.0 - abs(n.z);
    float alpha = uColor.a + (1.0 - uColor.a) * 0.75 * rim * rim;
    color = vec4(pow(base * light + shine, vec3(1.0 / 2.2)), alpha);
}"""
    }
}
