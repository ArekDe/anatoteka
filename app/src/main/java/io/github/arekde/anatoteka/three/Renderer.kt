package io.github.arekde.anatoteka.three

import android.opengl.GLES30.*

class Scene(val camera: Camera, val layers: Layers, val background: Rgb = Rgb(1f, 1f, 1f))

/** Rysuje [Scene]. Wszystkie metody wołaj z wątku, na którym utworzono [Egl]. */
class Renderer(model: Model3D) {
    private val program = link()
    private val vao: Int
    private val uMvp = uniform("uMvp")
    private val uRot = uniform("uRot")
    private val uLo = uniform("uLo")
    private val uSize = uniform("uSize")
    private val uColor = uniform("uColor")
    private val uGloss = uniform("uGloss")
    private val uMirror = uniform("uMirror")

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

        for (l in s.layers.solid) if (visible(l.part, mvp)) {
            // Kości lekko w głąb, przyczepy lekko ku kamerze: inaczej pola migoczą na powierzchni kości.
            when (l.part.kind) {
                PartKind.BONE -> glPolygonOffset(1f, 2f)
                PartKind.ORIGIN, PartKind.INSERTION -> glPolygonOffset(-1f, -4f)
                else -> glPolygonOffset(0f, 0f)
            }
            draw(l)
        }
        glPolygonOffset(0f, 0f)
        val ghosts = s.layers.ghosts.filter { visible(it.part, mvp) }
        if (ghosts.isEmpty()) return
        // Najpierw sama głębia, potem kolor: widać tylko wierzchnią warstwę, bez prześwitujących ścian w środku.
        // Kości i mięśnie osobno, żeby mięsień nie zasłaniał przezroczystej kości pod spodem.
        for (group in ghosts.partition { it.part.kind == PartKind.BONE }.toList()) {
            glColorMask(false, false, false, false)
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
        // Indeksy części liczą się od jej pierwszego wierzchołka, więc przesuwamy początek danych.
        val at = p.firstVertex * Model3D.VERTEX_BYTES
        glVertexAttribPointer(0, 3, GL_UNSIGNED_SHORT, true, Model3D.VERTEX_BYTES, at)
        glVertexAttribPointer(1, 1, GL_UNSIGNED_BYTE, true, Model3D.VERTEX_BYTES, at + 6)
        glVertexAttribPointer(2, 3, GL_BYTE, true, Model3D.VERTEX_BYTES, at + 8)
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
layout(location = 1) in float aAo;
layout(location = 2) in vec3 aNormal;
uniform mat4 uMvp;
uniform mat3 uRot;
uniform vec3 uLo, uSize;
out vec3 vNormal;
out float vAo;
void main() {
    gl_Position = uMvp * vec4(uLo + aPos * uSize, 1.0);
    vNormal = uRot * (uSize.x < 0.0 ? vec3(-aNormal.x, aNormal.yz) : aNormal);
    vAo = aAo;
}"""
        const val FRAGMENT = """#version 300 es
precision highp float;
in vec3 vNormal;
in float vAo;
uniform vec4 uColor;
uniform float uGloss;
uniform bool uMirror;
out vec4 color;
void main() {
    vec3 n = normalize(vNormal);
    if (gl_FrontFacing == uMirror) n = -n;
    vec3 key = normalize(vec3(-0.55, 0.75, 0.80));
    vec3 fill = normalize(vec3(0.85, 0.10, 0.60));
    float ao = mix(0.35, 1.0, vAo);
    float ambient = mix(0.26, 0.46, n.y * 0.5 + 0.5) * ao;
    float light = ambient + 0.80 * max(dot(n, key), 0.0) * mix(0.7, 1.0, ao) + 0.24 * max(dot(n, fill), 0.0) * ao;
    float shine = uGloss * pow(max(dot(n, normalize(key + vec3(0.0, 0.0, 1.0))), 0.0), 36.0) * ao;
    // Przezroczyste mięśnie są mocniej kryte na krawędziach, dzięki czemu widać, gdzie kończy się każdy z nich.
    float rim = 1.0 - abs(n.z);
    float alpha = uColor.a + (1.0 - uColor.a) * 0.75 * rim * rim;
    color = vec4(pow(uColor.rgb * light + shine, vec3(1.0 / 2.2)), alpha);
}"""
    }
}
