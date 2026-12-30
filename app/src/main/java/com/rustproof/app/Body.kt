package com.rustproof.app

import android.graphics.SurfaceTexture
import android.opengl.*
import android.os.Handler
import android.os.HandlerThread
import android.util.Log
import android.view.TextureView
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import java.nio.Buffer
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.*
import android.opengl.GLES30 as G

/**
 * Üç boyutlu hareket çizici. web/uc.js ile aynı veriyi, aynı gölgelendiricileri ve aynı kamerayı kullanır; dosya biçimleri orada yazılı.
 * Veriyi tools/library/build.py üretir. Gölgelendiricilerin aynı kaldığını LibraryTest denetler.
 */
object Body {
    const val BONES = 27
    /** Parça türünün kanal sayısı: 0 çubuk, 1 hazır şekil, 2 ölçüsü kanalda gelen yuvarlak köşeli kutu. */
    val WIDTH = intArrayOf(6, 7, 10)
    private fun read(name: String): ByteBuffer = ByteBuffer.wrap(App.ctx.assets.open(name).use { it.readBytes() }).order(ByteOrder.LITTLE_ENDIAN)
    private fun ByteBuffer.shorts(n: Int) = ShortArray(n).also { asShortBuffer().get(it); position(position() + n * 2) }
    private fun ByteBuffer.bytes(n: Int) = ByteArray(n).also { get(it) }

    /** Deri: konumlar santimetrenin yüzde biri, kas uzaklıkları işaretli (artı içeride). */
    class Skin(b: ByteBuffer) {
        val n = b.int; val t = b.int; val k = b.int; val e = b.int; private val bones = b.int; val joint = b.shorts(bones * 3)
        val pos = b.shorts(n * 3); val loose = b.shorts(e * 3); val flat = b.shorts(e * 3); val hand = b.shorts(e); val tri = b.shorts(t * 3)
        val bone = b.bytes(n * 4); val weight = b.bytes(n * 4); val muscle = b.bytes(n * k); val nor = b.bytes(n * 3); val looseN = b.bytes(e * 3); val flatN = b.bytes(e * 3)
    }
    class Shape(val pos: ShortArray, val tri: ShortArray, val nor: ByteArray)
    class Part(val type: Int, val stuff: Int, val n: Int, val a: Int, val b: Int, val ch: ShortArray)
    /** main ve side: ana ve yardımcı kasların bitleri, sol ve sağ yan ayrı. */
    class Motion(val n: Int, val kind: Int, val ms: Int, val hands: IntArray, val yaw: Float, val pitch: Float, val main: IntArray, val side: IntArray, val floor: Boolean, val ends: List<FloatArray>, val bones: List<ShortArray>, val parts: List<Part>)
    /** Oynatma için yeten baş kısım. */
    class Head(val kind: Int, val ms: Int, val yaw: Float, val pitch: Float)

    val skin by lazy { Skin(read("govde.bin")) }
    val shapes by lazy { val b = read("sekil.bin"); List(b.int) { val v = b.int; val t = b.int; val p = b.shorts(v * 3); val i = b.shorts(t * 3); val n = b.bytes(v * 3); while (b.position() % 4 != 0) b.get(); Shape(p, i, n) } }
    private val raw by lazy { read("hareket.bin") }
    val count get() = raw.getInt(0)
    private val base get() = 4 + (count + 1) * 4
    private fun start(i: Int) = raw.getInt(4 + i * 4)
    private fun at(p: Int) = raw.getShort(base + p * 2).toInt()
    fun head(i: Int): Head { val p = start(i); return Head(at(p + 1), at(p + 2), at(p + 5) / 10f, at(p + 6) / 10f) }

    fun motion(i: Int): Motion {
        var p = start(i); val h = IntArray(18) { at(p + it) }; p += 18; val n = h[0]
        val ends = List(h[10]) { FloatArray(3) { at(p++) / 50f } }
        fun channels(k: Int, n: Int) = ShortArray(k * n).also { o -> for (c in 0 until k) { var v = 0; for (f in 0 until n) { v = (v + at(p++)).toShort().toInt(); o[f * k + c] = v.toShort() } } }
        val bones = List(BONES) { channels(7, n) }
        val parts = List(h[11]) { val t = at(p); val s = at(p + 1); val m = at(p + 2); val a = at(p + 3); val b = at(p + 4); p += 5; Part(t, s, m, a, b, channels(WIDTH[t], m)) }
        check(p == start(i + 1)) { "hareket $i bozuk" }
        return Motion(n, h[1], h[2], intArrayOf(h[3], h[4]), h[5] / 10f, h[6] / 10f, intArrayOf((h[7] and 0xffff) or (h[12] shl 16), (h[14] and 0xffff) or (h[16] shl 16)), intArrayOf((h[8] and 0xffff) or (h[13] shl 16), (h[15] and 0xffff) or (h[17] shl 16)), h[9] != 0, ends, bones, parts)
    }
    fun warm() { skin; shapes; raw }
}

object Shaders {
    const val COMMON = """#version 300 es
precision highp float;
uniform mat4 uVP,uGolge;
out vec3 vP,vN;out vec4 vG;out vec4 vK;
"""
    const val BODY_VS = COMMON + """
layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;layout(location=2) in vec4 aB;layout(location=3) in vec4 aW;layout(location=4) in vec4 aK;
uniform vec4 uQ[27];uniform vec4 uD[27];
vec3 don(vec4 q,vec3 v){return v+2.*cross(q.yzw,cross(q.yzw,v)+q.x*v);}
vec3 kay(vec4 q,vec4 d){return 2.*(q.x*d.yzw-d.x*q.yzw+cross(q.yzw,d.yzw));}
void main(){
 ivec4 b=ivec4(aB);vec4 q0=uQ[b.x],q=q0*aW.x,d=uD[b.x]*aW.x;
 float s=dot(q0,uQ[b.y])<0.?-aW.y:aW.y;q+=uQ[b.y]*s;d+=uD[b.y]*s;
 s=dot(q0,uQ[b.z])<0.?-aW.z:aW.z;q+=uQ[b.z]*s;d+=uD[b.z]*s;
 s=dot(q0,uQ[b.w])<0.?-aW.w:aW.w;q+=uQ[b.w]*s;d+=uD[b.w]*s;
 float l=length(q);q/=l;d/=l;
 vP=don(q,aP*.01)+kay(q,d);
 float g=0.,k=0.;vec3 y=vec3(0.);
 for(int i=0;i<4;i++){int j=b[i];if(j==2||j==5||j==16)g+=aW[i];else if(j==6||j==7||j==17||j==18)k+=aW[i];y+=aW[i]*(don(uQ[j],aP*.01)+kay(uQ[j],uD[j]));}
 vP=mix(vP,y,.9*smoothstep(0.,.14,g*k));vN=don(q,aN);vK=aK;vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);
}"""
    const val PART_VS = COMMON + """
layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;
uniform vec4 uR;uniform vec3 uT;uniform vec4 uA,uB;uniform int uTur;
vec3 don(vec4 q,vec3 v){return v+2.*cross(q.yzw,cross(q.yzw,v)+q.x*v);}
void main(){
 if(uTur==0){vec3 y=uB.xyz-uA.xyz;float L=length(y);y=L>1e-3?y/L:vec3(0,1,0);vec3 x=normalize(cross(abs(y.y)<.9?vec3(0,1,0):vec3(1,0,0),y)),z=cross(x,y);
  vec3 n=x*aN.x+y*aN.y+z*aN.z;vP=mix(uA.xyz,uB.xyz,aP.y)+n*mix(uA.w,uB.w,aP.y);vN=n;}
 else if(uTur==2){vP=don(uR,aP*(uA.xyz-uA.w)+aN*uA.w)+uT;vN=don(uR,aN);}
 else{vP=don(uR,aP*.02)+uT;vN=don(uR,aN);}
 vK=vec4(-1,-1,-1,0);vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);
}"""
    const val LIT_FS = """#version 300 es
precision highp float;precision highp sampler2DShadow;
in vec3 vP,vN;in vec4 vG;in vec4 vK;
uniform vec3 uGoz,uIsik,uRenk,uRenkDon,uSol;uniform float uParlak,uKenar,uSaydam;uniform int uGovde;uniform sampler2DShadow uDerin;
out vec4 c;
float golge(vec3 n){vec3 p=vG.xyz/vG.w*.5+.5;if(any(greaterThan(abs(p-.5),vec3(.5))))return 1.;p.z-=.0016+.0035*(1.-max(dot(n,uIsik),0.));float s=0.;vec2 t=1.6/vec2(textureSize(uDerin,0));
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)s+=texture(uDerin,vec3(p.xy+vec2(i,j)*t,p.z));return s/9.;}
float cizgi(float x){float w=max(fwidth(x),.012);return smoothstep(-w,w,x);}
void main(){
 vec3 n=normalize(vN),v=normalize(uGoz-vP);if(dot(n,v)<0.&&uGovde==0)n=-n;
 vec3 r=uRenk;float p=uParlak;
 if(uGovde==1){
  float don=cizgi(vK.z);r=mix(r,uRenkDon,don);p=mix(p,.06,don);
  float bel=cizgi(vK.z)*(1.-cizgi(vK.z-.055));r=mix(r,uRenkDon*2.4+.012,bel*.55);
  float y=cizgi(vK.y);r=mix(r,mix(r,uSol,.62),y);
  float a=cizgi(vK.x);r=mix(r,vec3(.62,.020,.018),a);
  float kenar=max(a*(1.-smoothstep(0.,.05,vK.x)),y*(1.-a)*(1.-smoothstep(0.,.05,vK.y)));r*=1.-.32*kenar;
 }
 float nl=dot(n,uIsik),g=uSaydam<1.?1.:mix(uGovde==1?0.:.5,1.,golge(n)),k=max(nl,0.)*g;
 vec3 sag=normalize(cross(uIsik,vec3(0,1,0)));float dolgu=max(dot(n,normalize(-sag+vec3(0,.2,0)+v*.6)),0.);
 float gok=.5+.5*n.y,f=pow(1.-max(dot(n,v),0.),3.);
 vec3 h=normalize(uIsik+v);float par=pow(max(dot(n,h),0.),mix(18.,70.,uParlak))*p*g;
 float cuk=uGovde==1?clamp(1.+vK.w*1.5,.45,1.25):1.;
 vec3 o=r*(k*1.3*mix(1.,cuk,.55)+(dolgu*.2+mix(vec3(.09,.085,.08),vec3(.27,.28,.30),gok))*cuk)+par*vec3(1.)*cuk+f*uKenar*(.35+.65*gok);
 o=o/(1.+max(max(o.r,o.g),o.b)*.12);
 c=vec4(pow(o,vec3(1./2.2))*uSaydam,uSaydam);
}"""
    const val DEPTH_FS = """#version 300 es
precision mediump float;in vec3 vP;void main(){}"""
    const val FLOOR_VS = """#version 300 es
precision highp float;layout(location=0) in vec2 aP;uniform mat4 uVP,uGolge;uniform vec4 uYer;out vec4 vG;out vec2 vU;out vec3 vP;
void main(){vP=vec3(uYer.x+aP.x*uYer.z,-.15,uYer.y+aP.y*uYer.w);vU=aP;vG=uGolge*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);}"""
    const val FLOOR_FS = """#version 300 es
precision highp float;precision highp sampler2DShadow;in vec4 vG;in vec2 vU;in vec3 vP;uniform sampler2DShadow uDerin;uniform float uGuc;uniform vec3 uZemin;uniform float uZeminA;out vec4 c;
void main(){vec3 p=vG.xyz/vG.w*.5+.5;p.z-=.002;vec2 t=1./vec2(textureSize(uDerin,0));float s=0.;
 for(int i=0;i<28;i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)*2.1;s+=texture(uDerin,vec3(p.xy+vec2(cos(a),sin(a))*r*t,p.z));}
 float g=1.-s/28.;float k=1.-smoothstep(.35,1.,length(vU));float z=k*uZeminA;float a=g*uGuc*k;float A=a+z*(1.-a);c=vec4(uZemin*z*(1.-a),A);}"""
}

/** Bir karede çizilecek her şey. yaw ve pitch derece; t 0..1 hareketin yeri. */
data class Shot(val move: Int, val t: Float, val dark: Boolean, val yaw: Float, val pitch: Float)

/** GL çağrıları. Yalnızca bir GL bağlamı açıkken, onun iş parçacığında kullanılır. */
class BodyRenderer {
    private class Program(vs: String, fs: String) {
        val id = G.glCreateProgram(); private val at = HashMap<String, Int>()
        init {
            for ((type, src) in listOf(G.GL_VERTEX_SHADER to vs, G.GL_FRAGMENT_SHADER to fs)) {
                val s = G.glCreateShader(type); G.glShaderSource(s, src); G.glCompileShader(s)
                val ok = IntArray(1); G.glGetShaderiv(s, G.GL_COMPILE_STATUS, ok, 0); check(ok[0] != 0) { "gölgelendirici: " + G.glGetShaderInfoLog(s) }
                G.glAttachShader(id, s)
            }
            G.glLinkProgram(id); val ok = IntArray(1); G.glGetProgramiv(id, G.GL_LINK_STATUS, ok, 0); check(ok[0] != 0) { "bağlama: " + G.glGetProgramInfoLog(id) }
        }
        operator fun get(n: String) = at.getOrPut(n) { G.glGetUniformLocation(id, n) }
        fun v3(n: String, v: FloatArray) = G.glUniform3fv(this[n], 1, v, 0)
        fun f(n: String, v: Float) = G.glUniform1f(this[n], v)
        fun i(n: String, v: Int) = G.glUniform1i(this[n], v)
        fun m(n: String, v: FloatArray) = G.glUniformMatrix4fv(this[n], 1, false, v, 0)
    }
    private class Mesh(val vao: Int, val count: Int)
    private class Look(val skin: FloatArray, val short: FloatArray, val side: FloatArray, val stuff: List<Pair<FloatArray, Float>>, val rim: Float, val shade: Float, val ground: FloatArray, val groundA: Float)

    private val light = Look(rgb(.80f, .80f, .81f), rgb(.012f, .012f, .014f), rgb(.70f, .20f, .16f), listOf(rgb(.16f, .165f, .175f) to .55f, rgb(.028f, .029f, .032f) to .10f, rgb(.075f, .077f, .083f) to .07f, rgb(.05f, .05f, .055f) to .1f, rgb(.55f, .55f, .55f) to 0f, rgb(.42f, .43f, .45f) to .22f, rgb(.055f, .057f, .063f) to .3f), .05f, .34f, rgb(0f, 0f, 0f), 0f)
    private val night = Look(rgb(.80f, .80f, .81f), rgb(.018f, .018f, .021f), rgb(.70f, .20f, .16f), listOf(rgb(.50f, .51f, .53f) to .55f, rgb(.10f, .103f, .11f) to .10f, rgb(.17f, .175f, .185f) to .07f, rgb(.42f, .42f, .44f) to .1f, rgb(.25f, .25f, .26f) to 0f, rgb(.33f, .34f, .36f) to .22f, rgb(.13f, .133f, .14f) to .3f), .16f, .8f, rgb(.105f, .105f, .112f), 1f)
    private fun rgb(r: Float, g: Float, b: Float) = floatArrayOf(r, g, b)

    private val body = Program(Shaders.BODY_VS, Shaders.LIT_FS); private val part = Program(Shaders.PART_VS, Shaders.LIT_FS)
    private val bodyD = Program(Shaders.BODY_VS, Shaders.DEPTH_FS); private val partD = Program(Shaders.PART_VS, Shaders.DEPTH_FS); private val ground = Program(Shaders.FLOOR_VS, Shaders.FLOOR_FS)
    private val skin = Body.skin
    private val posB: Int; private val norB: Int; private val musB: Int
    private val skinVao: Int; private val shapes: List<Mesh>; private val rod: Mesh; private val block: Mesh; private val quad: Int
    private val depthTex: Int; private val depthFbo: Int
    private var now = -1; private lateinit var m: Body.Motion
    private val rot = FloatArray(Body.BONES * 4); private val dual = FloatArray(Body.BONES * 4)

    private fun <T : Buffer> direct(bytes: Int, f: ByteBuffer.() -> T): Buffer = ByteBuffer.allocateDirect(bytes).order(ByteOrder.nativeOrder()).let { it.f(); it.position(0) }
    private fun buf(v: ShortArray) = direct(v.size * 2) { asShortBuffer().put(v) }
    private fun buf(v: ByteArray) = direct(v.size) { put(v) }
    private fun buf(v: FloatArray) = direct(v.size * 4) { asFloatBuffer().put(v) }
    private fun one(f: (Int, IntArray, Int) -> Unit) = IntArray(1).also { f(1, it, 0) }[0]
    private fun vbo(target: Int, size: Int, data: Buffer?) = one(G::glGenBuffers).also { G.glBindBuffer(target, it); G.glBufferData(target, size, data, if (data == null) G.GL_DYNAMIC_DRAW else G.GL_STATIC_DRAW) }
    private fun attr(i: Int, n: Int, type: Int, norm: Boolean, stride: Int, at: Int = 0) { G.glEnableVertexAttribArray(i); G.glVertexAttribPointer(i, n, type, norm, stride, at) }
    private fun vao() = one(G::glGenVertexArrays).also { G.glBindVertexArray(it) }
    /** Üçlüleri dörtlü adıma yayar: GL tamponları 4'ün katı adımla hızlı okunur. */
    private fun pad(v: ShortArray) = ShortArray(v.size / 3 * 4).also { o -> for (i in 0 until v.size / 3) { o[i * 4] = v[i * 3]; o[i * 4 + 1] = v[i * 3 + 1]; o[i * 4 + 2] = v[i * 3 + 2] } }
    private fun pad(v: ByteArray) = ByteArray(v.size / 3 * 4).also { o -> for (i in 0 until v.size / 3) { o[i * 4] = v[i * 3]; o[i * 4 + 1] = v[i * 3 + 1]; o[i * 4 + 2] = v[i * 3 + 2] } }

    init {
        val A = G.GL_ARRAY_BUFFER; val E = G.GL_ELEMENT_ARRAY_BUFFER
        skinVao = vao()
        posB = vbo(A, skin.n * 8, null); attr(0, 3, G.GL_SHORT, false, 8); norB = vbo(A, skin.n * 4, null); attr(1, 3, G.GL_BYTE, true, 4)
        vbo(A, skin.bone.size, buf(skin.bone)); attr(2, 4, G.GL_UNSIGNED_BYTE, false, 4); vbo(A, skin.weight.size, buf(skin.weight)); attr(3, 4, G.GL_UNSIGNED_BYTE, true, 4)
        musB = vbo(A, skin.n * 4, null); attr(4, 4, G.GL_BYTE, true, 4); vbo(E, skin.tri.size * 2, buf(skin.tri))
        shapes = Body.shapes.map { s -> val v = vao(); val p = pad(s.pos); vbo(A, p.size * 2, buf(p)); attr(0, 3, G.GL_SHORT, false, 8); val n = pad(s.nor); vbo(A, n.size, buf(n)); attr(1, 3, G.GL_BYTE, true, 4); vbo(E, s.tri.size * 2, buf(s.tri)); Mesh(v, s.tri.size) }
        // Uçları yuvarlak çubuk: bar, kablo, lastik ve demirler.
        val k = 20; val h = 6; val p = ArrayList<Float>(); val t = ArrayList<Short>()
        for (y in 0..1) for (i in 0..h) for (j in 0 until k) { val a = (if (y == 1) i / h.toFloat() else i / h.toFloat() - 1) * PI.toFloat() / 2; val b = j / k.toFloat() * 2 * PI.toFloat(); p += listOf(0f, y.toFloat(), 0f, cos(a) * cos(b), sin(a), cos(a) * sin(b)) }
        for (i in 0 until 2 * h + 1) for (j in 0 until k) { val a = i * k + j; val b = i * k + (j + 1) % k; for (q in intArrayOf(a, a + k, b, b, a + k, b + k)) t += q.toShort() }
        val rv = vao(); vbo(A, p.size * 4, buf(p.toFloatArray())); attr(0, 3, G.GL_FLOAT, false, 24); attr(1, 3, G.GL_FLOAT, false, 24, 12); vbo(E, t.size * 2, buf(t.toShortArray())); rod = Mesh(rv, t.size)
        // Köşeleri yuvarlak kutu: köşe işareti ve normal; ölçüsü çizilirken verilir.
        val kk = 3; val cols = 4 * (kk + 1); val bp = ArrayList<Float>(); val bt = ArrayList<Short>()
        for (i in 0 until 2 * (kk + 1)) for (j in 0 until cols) { val q = j / (kk + 1); val a = (if (i > kk) i - kk - 1 else i - kk) / kk.toFloat() * PI.toFloat() / 2; val b = (q + j % (kk + 1) / kk.toFloat()) * PI.toFloat() / 2; bp += listOf(if (q == 0 || q == 3) 1f else -1f, if (i > kk) 1f else -1f, if (q < 2) 1f else -1f, cos(a) * cos(b), sin(a), cos(a) * sin(b)) }
        for (i in 0 until 2 * kk + 1) for (j in 0 until cols) { val a = i * cols + j; val b = i * cols + (j + 1) % cols; for (q in intArrayOf(a, a + cols, b, b, a + cols, b + cols)) bt += q.toShort() }
        for (o in intArrayOf(0, (2 * kk + 1) * cols)) for (q in if (o > 0) intArrayOf(0, 2, 1, 0, 3, 2) else intArrayOf(0, 1, 2, 0, 2, 3)) bt += (o + q * (kk + 1)).toShort()
        val bv = vao(); vbo(A, bp.size * 4, buf(bp.toFloatArray())); attr(0, 3, G.GL_FLOAT, false, 24); attr(1, 3, G.GL_FLOAT, false, 24, 12); vbo(E, bt.size * 2, buf(bt.toShortArray())); block = Mesh(bv, bt.size)
        quad = vao(); vbo(A, 32, buf(floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f))); attr(0, 2, G.GL_FLOAT, false, 0); G.glBindVertexArray(0)
        depthTex = one(G::glGenTextures); G.glBindTexture(G.GL_TEXTURE_2D, depthTex); G.glTexStorage2D(G.GL_TEXTURE_2D, 1, G.GL_DEPTH_COMPONENT24, MAP, MAP)
        for ((a, v) in listOf(G.GL_TEXTURE_MIN_FILTER to G.GL_LINEAR, G.GL_TEXTURE_MAG_FILTER to G.GL_LINEAR, G.GL_TEXTURE_WRAP_S to G.GL_CLAMP_TO_EDGE, G.GL_TEXTURE_WRAP_T to G.GL_CLAMP_TO_EDGE, G.GL_TEXTURE_COMPARE_MODE to G.GL_COMPARE_REF_TO_TEXTURE, G.GL_TEXTURE_COMPARE_FUNC to G.GL_LEQUAL)) G.glTexParameteri(G.GL_TEXTURE_2D, a, v)
        depthFbo = one(G::glGenFramebuffers); G.glBindFramebuffer(G.GL_FRAMEBUFFER, depthFbo); G.glFramebufferTexture2D(G.GL_FRAMEBUFFER, G.GL_DEPTH_ATTACHMENT, G.GL_TEXTURE_2D, depthTex, 0)
        G.glDrawBuffers(1, intArrayOf(G.GL_NONE), 0); G.glReadBuffer(G.GL_NONE)
        check(G.glCheckFramebufferStatus(G.GL_FRAMEBUFFER) == G.GL_FRAMEBUFFER_COMPLETE) { "gölge tamponu" }
        G.glBindFramebuffer(G.GL_FRAMEBUFFER, 0); fail("kurulum")
    }
    private fun fail(where: String) { val e = G.glGetError(); check(e == 0) { "GL $where 0x${e.toString(16)}" } }

    /** Hareketin el biçimlerini ve kas boyalarını tamponlara yazar. */
    private fun select(i: Int) {
        if (i == now) return
        m = Body.motion(i); val s = skin; val pos = pad(s.pos); val nor = pad(s.nor); val mus = ByteArray(s.n * 4)
        val single = m.main[0] != m.main[1] || m.side[0] != m.side[1]
        for (j in 0 until s.n) {
            var a = -127; var b = -127; val o = j * s.k
            for (q in 0..(if (single) 1 else 0)) {
                val edge = if (single) (if (q == 0) 1 else -1) * s.pos[j * 3] / 5 else 127 // gövdenin orta çizgisine uzaklık
                for (k in 0 until s.k - 2) { val v = min(s.muscle[o + k].toInt(), edge); if (m.main[q] shr k and 1 == 1 && v > a) a = v; if (m.side[q] shr k and 1 == 1 && v > b) b = v }
            }
            mus[j * 4] = a.toByte(); mus[j * 4 + 1] = b.toByte(); mus[j * 4 + 2] = s.muscle[o + s.k - 2]; mus[j * 4 + 3] = s.muscle[o + s.k - 1]
        }
        for (e in 0 until s.e) {
            val j = s.hand[e].toInt() and 0xffff; val f = m.hands[if (pos[j * 4] > 0) 0 else 1]; if (f == 0) continue
            val q = if (f == 1) s.loose else s.flat; val n = if (f == 1) s.looseN else s.flatN
            for (k in 0..2) { pos[j * 4 + k] = q[e * 3 + k]; nor[j * 4 + k] = n[e * 3 + k] }
        }
        G.glBindVertexArray(0)
        for ((b, d, n) in listOf(Triple(posB, buf(pos), pos.size * 2), Triple(norB, buf(nor), nor.size), Triple(musB, buf(mus), mus.size))) { G.glBindBuffer(G.GL_ARRAY_BUFFER, b); G.glBufferSubData(G.GL_ARRAY_BUFFER, 0, n, d) }
        now = i
    }

    private fun sample(ch: ShortArray, k: Int, n: Int, t: Float) = FloatArray(k).also { o ->
        val f = if (n < 2) 0f else min(t * (n - 1), n - 1.0001f); val i = f.toInt(); val u = f - i
        for (c in 0 until k) { val a = ch[i * k + c].toFloat(); o[c] = if (n < 2) a else a + (ch[(i + 1) * k + c] - a) * u }
    }
    private fun unit(q: FloatArray) { val l = sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]).let { if (it == 0f) 1f else it }; for (c in 0..3) q[c] /= l }
    private fun dot(a: FloatArray, b: FloatArray) = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    private fun cross(a: FloatArray, b: FloatArray) = floatArrayOf(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    private fun norm(v: FloatArray): FloatArray { val l = sqrt(dot(v, v)).let { if (it == 0f) 1f else it }; return FloatArray(3) { v[it] / l } }
    private fun times(a: FloatArray, b: FloatArray) = FloatArray(16).also { Matrix.multiplyMM(it, 0, a, 0, b, 0) }
    private fun look(eye: FloatArray, to: FloatArray): FloatArray {
        val z = norm(FloatArray(3) { eye[it] - to[it] }); val x = norm(cross(if (abs(z[1]) > .99f) floatArrayOf(0f, 0f, 1f) else floatArrayOf(0f, 1f, 0f), z)); val y = cross(z, x)
        return floatArrayOf(x[0], y[0], z[0], 0f, x[1], y[1], z[1], 0f, x[2], y[2], z[2], 0f, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1f)
    }

    /** Kameranın baktığı, sağ ve yukarı yönleri. */
    private fun axes(yaw: Float, pit: Float): Triple<FloatArray, FloatArray, FloatArray> { val e = floatArrayOf(cos(yaw) * cos(pit), sin(pit), -sin(yaw) * cos(pit)); val r = floatArrayOf(-sin(yaw), 0f, -cos(yaw)); return Triple(e, r, cross(e, r)) }
    private var fitted = FloatArray(5); private var fittedFor: Any? = null
    /** Kamera: hareketin bütün uç noktaları her yönden kareye sığar. Uzaklık ve orta nokta yöne bağlı değildir, çevirirken kişi büyüyüp küçülmez. -> orta nokta, yukarı kayma, uzaklık */
    private fun fit(move: Int, pit: Float, ratio: Float, tan: Float): FloatArray {
        val key = Triple(move, pit, ratio); if (key == fittedFor) return fitted
        val o = FloatArray(3) { k -> (m.ends.minOf { it[k] } + m.ends.maxOf { it[k] }) / 2 }
        val u = (0 until 24).flatMap { a -> val (e, r, up) = axes(a * PI.toFloat() / 12, pit); m.ends.map { p -> val q = FloatArray(3) { p[it] - o[it] }; floatArrayOf(dot(q, r), dot(q, up), dot(q, e)) } }
        var cy = 0f; var d = 58f / tan
        for (k in 0..3) {
            var y0 = 1e9f; var y1 = -1e9f
            for (q in u) { val f = if (k > 0) d - q[2] else 1f; y0 = min(y0, (q[1] - cy) / f); y1 = max(y1, (q[1] - cy) / f) }
            cy += (y0 + y1) / 2 * (if (k > 0) d else 1f); d = 58f / tan
            for (q in u) d = max(d, q[2] + max(abs(q[0]) / (tan * ratio), abs(q[1] - cy) / tan))
        }
        fittedFor = key; fitted = floatArrayOf(o[0], o[1], o[2], cy, d); return fitted
    }

    fun draw(w: Int, h: Int, s: Shot) {
        select(s.move); val r = if (s.dark) night else light; val yaw = Math.toRadians(s.yaw.toDouble()).toFloat(); val pit = Math.toRadians(s.pitch.toDouble()).toFloat()
        val fov = .42f; val ratio = w / h.toFloat(); val c = fit(s.move, pit, ratio, tan(fov / 2) / 1.06f); val d = c[4]
        val (e, right, up) = axes(yaw, pit); val mid = FloatArray(3) { c[it] + up[it] * c[3] }; val eye = FloatArray(3) { mid[it] + e[it] * d }
        val near = max(20f, d - 420); val far = d + 420; val f = 1 / tan(fov / 2)
        val vp = times(floatArrayOf(f / ratio, 0f, 0f, 0f, 0f, f, 0f, 0f, 0f, 0f, (far + near) / (near - far), -1f, 0f, 0f, 2 * far * near / (near - far), 0f), look(eye, mid))
        val sun = norm(floatArrayOf(e[0] * .55f - right[0] * .55f, .92f, e[2] * .55f - right[2] * .55f))
        val rr = m.ends.maxOf { q -> sqrt((0..2).sumOf { ((q[it] - mid[it]) * (q[it] - mid[it])).toDouble() }).toFloat() } + 8; val fz = rr * 2 + 300
        val sunVp = times(floatArrayOf(1 / rr, 0f, 0f, 0f, 0f, 1 / rr, 0f, 0f, 0f, 0f, -2 / (fz - 1), 0f, 0f, 0f, -(fz + 1) / (fz - 1), 1f), look(FloatArray(3) { mid[it] + sun[it] * (rr + 20) }, mid))
        val joint = Body.skin.joint
        for (k in 0 until Body.BONES) {
            val a = sample(m.bones[k], 7, m.n, s.t); unit(a); val x = a[1]; val y = a[2]; val z = a[3]; val v = a[0]; val o = k * 4
            val jx = joint[k * 3] / 100f; val jy = joint[k * 3 + 1] / 100f; val jz = joint[k * 3 + 2] / 100f; val ux = y * jz - z * jy + v * jx; val uy = z * jx - x * jz + v * jy; val uz = x * jy - y * jx + v * jz
            val tx = a[4] / 50 - jx - 2 * (y * uz - z * uy); val ty = a[5] / 50 - jy - 2 * (z * ux - x * uz); val tz = a[6] / 50 - jz - 2 * (x * uy - y * ux)
            for (c in 0..3) rot[o + c] = a[c]
            dual[o] = -.5f * (tx * x + ty * y + tz * z); dual[o + 1] = .5f * (tx * v + ty * z - tz * y); dual[o + 2] = .5f * (ty * v + tz * x - tx * z); dual[o + 3] = .5f * (tz * v + tx * y - ty * x)
        }
        val parts = m.parts.map { p -> p to sample(p.ch, Body.WIDTH[p.type], p.n, s.t).also { if (p.type != 0) unit(it) } }

        G.glEnable(G.GL_DEPTH_TEST); G.glDisable(G.GL_BLEND); G.glDisable(G.GL_CULL_FACE)
        G.glBindFramebuffer(G.GL_FRAMEBUFFER, depthFbo); G.glViewport(0, 0, MAP, MAP); G.glClear(G.GL_DEPTH_BUFFER_BIT); G.glEnable(G.GL_POLYGON_OFFSET_FILL); G.glPolygonOffset(1.5f, 2f)
        G.glUseProgram(bodyD.id); bodyD.m("uVP", sunVp); drawSkin(bodyD); G.glUseProgram(partD.id); partD.m("uVP", sunVp); for ((p, a) in parts) if (p.stuff != 4) drawPart(partD, p, a); G.glDisable(G.GL_POLYGON_OFFSET_FILL)
        G.glBindFramebuffer(G.GL_FRAMEBUFFER, 0); G.glViewport(0, 0, w, h); G.glClearColor(0f, 0f, 0f, 0f); G.glClear(G.GL_COLOR_BUFFER_BIT or G.GL_DEPTH_BUFFER_BIT); G.glActiveTexture(G.GL_TEXTURE0); G.glBindTexture(G.GL_TEXTURE_2D, depthTex)
        if (m.floor) {
            G.glEnable(G.GL_BLEND); G.glBlendFunc(G.GL_ONE, G.GL_ONE_MINUS_SRC_ALPHA); G.glDepthMask(false); G.glUseProgram(ground.id); ground.m("uVP", vp); ground.m("uGolge", sunVp)
            val a0 = m.ends.minOf { it[0] }; val a1 = m.ends.maxOf { it[0] }; val b0 = m.ends.minOf { it[2] }; val b1 = m.ends.maxOf { it[2] }
            G.glUniform4f(ground["uYer"], (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) * .72f + 26, (b1 - b0) * .72f + 26); ground.f("uGuc", r.shade); ground.v3("uZemin", r.ground); ground.f("uZeminA", r.groundA); ground.i("uDerin", 0)
            G.glBindVertexArray(quad); G.glDrawArrays(G.GL_TRIANGLE_STRIP, 0, 4); G.glDepthMask(true); G.glDisable(G.GL_BLEND)
        }
        fun common(p: Program) { G.glUseProgram(p.id); p.m("uVP", vp); p.m("uGolge", sunVp); p.v3("uGoz", eye); p.v3("uIsik", sun); p.f("uKenar", r.rim); p.f("uSaydam", 1f); p.i("uDerin", 0) }
        common(body); body.v3("uRenk", r.skin); body.v3("uRenkDon", r.short); body.v3("uSol", r.side); body.f("uParlak", .13f); body.i("uGovde", 1); drawSkin(body)
        common(part); part.i("uGovde", 0)
        for ((p, a) in parts) if (p.stuff != 4) { val (c, shine) = r.stuff[p.stuff]; part.v3("uRenk", c); part.f("uParlak", shine); drawPart(part, p, a) }
        if (parts.any { it.first.stuff == 4 }) { // duvar: arkası görünsün
            G.glEnable(G.GL_BLEND); G.glBlendFunc(G.GL_ONE, G.GL_ONE_MINUS_SRC_ALPHA); G.glEnable(G.GL_CULL_FACE); part.v3("uRenk", r.stuff[4].first); part.f("uParlak", 0f); part.f("uSaydam", .22f)
            for ((p, a) in parts) if (p.stuff == 4) drawPart(part, p, a); G.glDisable(G.GL_CULL_FACE); G.glDisable(G.GL_BLEND)
        }
        G.glBindVertexArray(0); fail("çizim")
    }
    private fun drawSkin(p: Program) { G.glUniform4fv(p["uQ"], Body.BONES, rot, 0); G.glUniform4fv(p["uD"], Body.BONES, dual, 0); G.glBindVertexArray(skinVao); G.glDrawElements(G.GL_TRIANGLES, skin.t * 3, G.GL_UNSIGNED_SHORT, 0) }
    private fun drawPart(p: Program, q: Body.Part, a: FloatArray) {
        p.i("uTur", q.type)
        val mesh = if (q.type != 0) { G.glUniform4f(p["uR"], a[0], a[1], a[2], a[3]); G.glUniform3f(p["uT"], a[4] / 50, a[5] / 50, a[6] / 50); if (q.type > 1) block.also { G.glUniform4f(p["uA"], a[7] / 50, a[8] / 50, a[9] / 50, q.a / 50f) } else shapes[q.a] }
        else { G.glUniform4f(p["uA"], a[0] / 50, a[1] / 50, a[2] / 50, q.a / 50f); G.glUniform4f(p["uB"], a[3] / 50, a[4] / 50, a[5] / 50, q.b / 50f); rod }
        G.glBindVertexArray(mesh.vao); G.glDrawElements(G.GL_TRIANGLES, mesh.count, G.GL_UNSIGNED_SHORT, 0)
    }
    private companion object { const val MAP = 1024 }
}

/** Tek GL iş parçacığı ve tek bağlam: sayfa açılıp kapandıkça gölgelendiriciler yeniden derlenmez. */
object Stage {
    /** Telefon çizemiyorsa ekranlar hazır resimlere döner. */
    var broken by mutableStateOf(false)
        private set
    private val hand by lazy { HandlerThread("3b").apply { start() }.let { Handler(it.looper) } }
    private var dpy = EGL14.EGL_NO_DISPLAY; private var ctx = EGL14.EGL_NO_CONTEXT; private var cfg: EGLConfig? = null; private var idle = EGL14.EGL_NO_SURFACE
    private var paint: BodyRenderer? = null

    private fun open() {
        if (paint != null) return
        dpy = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY); val v = IntArray(2); check(EGL14.eglInitialize(dpy, v, 0, v, 1)) { "egl" }
        // Önce kenar yumuşatmalı ayar, telefon vermezse düz.
        cfg = listOf(4, 0).firstNotNullOfOrNull { ms ->
            val c = arrayOfNulls<EGLConfig>(1); val n = IntArray(1)
            val want = intArrayOf(EGL14.EGL_RENDERABLE_TYPE, EGLExt.EGL_OPENGL_ES3_BIT_KHR, EGL14.EGL_SURFACE_TYPE, EGL14.EGL_WINDOW_BIT or EGL14.EGL_PBUFFER_BIT, EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8, EGL14.EGL_ALPHA_SIZE, 8, EGL14.EGL_DEPTH_SIZE, 24, EGL14.EGL_SAMPLE_BUFFERS, if (ms > 0) 1 else 0, EGL14.EGL_SAMPLES, ms, EGL14.EGL_NONE)
            if (EGL14.eglChooseConfig(dpy, want, 0, c, 0, 1, n, 0) && n[0] > 0) c[0] else null
        } ?: error("egl ayarı yok")
        ctx = EGL14.eglCreateContext(dpy, cfg, EGL14.EGL_NO_CONTEXT, intArrayOf(EGL14.EGL_CONTEXT_CLIENT_VERSION, 3, EGL14.EGL_NONE), 0); check(ctx != EGL14.EGL_NO_CONTEXT) { "egl bağlamı" }
        idle = EGL14.eglCreatePbufferSurface(dpy, cfg, intArrayOf(EGL14.EGL_WIDTH, 1, EGL14.EGL_HEIGHT, 1, EGL14.EGL_NONE), 0)
        check(EGL14.eglMakeCurrent(dpy, idle, idle, ctx)) { "egl seçimi" }
        paint = BodyRenderer()
    }
    /** Gölgelendiricileri ekran açılmadan derler, ilk hareket beklemeden görünür. Sürücü asıl işi ilk çizime bırakır, onun için görünmeyen bir kare de çizilir. */
    fun warm() { hand.post { if (!broken) try { open(); paint!!.draw(1, 1, Shot(0, 0f, false, 0f, 0f)) } catch (e: Throwable) { fail(e) } } }
    /** Bağlam kaybolursa (sürücü yeniden başlarsa) her şey baştan kurulur. */
    private fun drop() {
        EGL14.eglMakeCurrent(dpy, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT)
        if (idle != EGL14.EGL_NO_SURFACE) EGL14.eglDestroySurface(dpy, idle)
        if (ctx != EGL14.EGL_NO_CONTEXT) EGL14.eglDestroyContext(dpy, ctx)
        idle = EGL14.EGL_NO_SURFACE; ctx = EGL14.EGL_NO_CONTEXT; paint = null
    }
    private fun fail(e: Throwable) { Log.e("Rustproof", "3B çizilemedi", e); runCatching { drop() }; Handler(App.ctx.mainLooper).post { broken = true } }

    /** Bir ekrana bağlı çizim yüzeyi. show en son isteneni çizer, arada kalan kareler atlanır. */
    class Window(private val st: SurfaceTexture, @Volatile var w: Int, @Volatile var h: Int) {
        private var surface = EGL14.EGL_NO_SURFACE; private var closed = false; private var lost = 0
        @Volatile private var next: Shot? = null
        private val job = Runnable { next?.let { draw(it) } }
        fun show(s: Shot) { next = s; hand.removeCallbacks(job); hand.post(job) }
        private fun draw(s: Shot) {
            if (closed || broken || w <= 0 || h <= 0) return
            try {
                open(); if (surface == EGL14.EGL_NO_SURFACE) { surface = EGL14.eglCreateWindowSurface(dpy, cfg, st, intArrayOf(EGL14.EGL_NONE), 0); check(surface != EGL14.EGL_NO_SURFACE) { "egl yüzeyi" } }
                if (!EGL14.eglMakeCurrent(dpy, surface, surface, ctx)) { again(s); return }
                paint!!.draw(w, h, s)
                if (EGL14.eglSwapBuffers(dpy, surface)) lost = 0 else again(s)
            } catch (e: Throwable) { fail(e) }
        }
        private fun again(s: Shot) { val e = EGL14.eglGetError(); check(++lost < 3) { "egl kayıp 0x${e.toString(16)}" }; if (surface != EGL14.EGL_NO_SURFACE) EGL14.eglDestroySurface(dpy, surface); surface = EGL14.EGL_NO_SURFACE; if (e == EGL14.EGL_CONTEXT_LOST) drop(); draw(s) }
        fun close() { hand.removeCallbacks(job); hand.post { closed = true; if (surface != EGL14.EGL_NO_SURFACE) { if (paint != null) EGL14.eglMakeCurrent(dpy, idle, idle, ctx); EGL14.eglDestroySurface(dpy, surface); surface = EGL14.EGL_NO_SURFACE }; st.release() } }
    }
}

/** Compose içine konan saydam yüzey. */
class BodyView(c: android.content.Context) : TextureView(c), TextureView.SurfaceTextureListener {
    private var win: Stage.Window? = null
    var shot: Shot? = null
        set(v) { field = v; if (v != null) win?.show(v) }
    init { isOpaque = false; surfaceTextureListener = this }
    override fun onSurfaceTextureAvailable(s: SurfaceTexture, w: Int, h: Int) { win = Stage.Window(s, w, h).also { n -> shot?.let { n.show(it) } } }
    override fun onSurfaceTextureSizeChanged(s: SurfaceTexture, w: Int, h: Int) { win?.let { n -> n.w = w; n.h = h; shot?.let { n.show(it) } } }
    override fun onSurfaceTextureDestroyed(s: SurfaceTexture): Boolean { win?.close(); win = null; return false }
    override fun onSurfaceTextureUpdated(s: SurfaceTexture) {}
}
