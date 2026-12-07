"""Small instanced OpenGL stage. Units are world coordinates, +Y up, +Z toward camera."""

import moderngl as gl, numpy as np, sys
from math import *
from functools import lru_cache
from PIL import Image

V = lambda *p: np.array(p, float)


def unit(a):
    return a / max(1e-9, np.linalg.norm(a))


def mix(a, b, t):
    return np.array(a) * (1 - t) + np.array(b) * t


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def rot(a=0, b=0, c=0):
    x, y, z = map(cos, (a, b, c))
    u, v, w = map(sin, (a, b, c))
    return (
        np.array([[z, -w, 0], [w, z, 0], [0, 0, 1]])
        @ np.array([[y, 0, v], [0, 1, 0], [-v, 0, y]])
        @ np.array([[1, 0, 0], [0, x, -u], [0, u, x]])
    )


I = rot()


@lru_cache(None)
def rgb(h):
    return tuple(int(h[j : j + 2], 16) / 255 for j in (0, 2, 4))


def mesh(kind):
    verts = []
    idx = []

    def grid(m, n, fn):
        base = len(verts)
        for i in range(m + 1):
            for j in range(n + 1):
                pt, norm = fn(i / m, j / n)
                verts.append([*pt, *norm])
                if i * j:
                    a = base + i * (n + 1) + j
                    idx.extend([a - n - 2, a - 1, a, a - n - 2, a, a - n - 1])

    if kind == "ball":

        def sphere(i, j):
            a = i * pi
            b = j * 2 * pi
            p = (sin(a) * cos(b), cos(a), sin(a) * sin(b))
            return p, p

        grid(16, 24, sphere)
    elif kind == "box":
        for axis in range(3):
            for side in (-1, 1):

                def face(i, j):
                    p = np.roll([side, 2 * i - 1, 2 * j - 1], axis)
                    return p, np.roll([side, 0, 0], axis)

                grid(1, 1, face)
    elif kind == "soft":
        for axis in range(3):
            for side in (-1, 1):

                def face(i, j):
                    q = [-1, -0.96, -0.86, 0, 0.86, 0.96, 1]
                    p = np.roll([side, q[round(i * 6)], q[round(j * 6)]], axis)
                    v = np.clip(p, -0.86, 0.86)
                    n = unit(p - v)
                    return v + n * 0.14, n

                grid(6, 6, face)
    else:

        def tube(i, j):
            a = j * 2 * pi
            x, z = cos(a), sin(a)
            if kind == "ring":
                b = i * 2 * pi
                return (
                    (1 + 0.09 * cos(b)) * x,
                    0.09 * sin(b),
                    (1 + 0.09 * cos(b)) * z,
                ), (cos(b) * x, sin(b), cos(b) * z)
            r, y, n, h = [
                (0, -1, 0, -1),
                (1, -1, 0, -1),
                (1, -1, 1, 0),
                (1, 1, 1, 0),
                (1, 1, 0, 1),
                (0, 1, 0, 1),
            ][round(i * 5)]
            return (r * x, y, r * z), (n * x, h, n * z)

        grid(10 if kind == "ring" else 5, 36, tube)
    return np.array(verts, "f4"), np.array(idx, "i4")


VS = """#version 330
in vec3 pos,normal,u,v,w,center,tint;in float shine;
uniform mat4 vp;out vec3 N,C,P;out float S;
void main(){mat3 M=mat3(u,v,w);P=M*pos+center;N=normalize(transpose(inverse(M))*normal);
C=tint;S=shine;gl_Position=vp*vec4(P,1.);}
"""
FS = """#version 330
in vec3 N,C,P;in float S;uniform vec3 eye,keyLight;out vec4 color;
void main(){
vec3 n=normalize(N);vec3 l=normalize(keyLight);vec3 e=normalize(eye-P);
float key=dot(n,l);float light=smoothstep(-.52,.8,key);
float rim=pow(1.-max(0.,dot(n,e)),3.)*max(0.,dot(n,normalize(vec3(.7,1.,-.4))));
vec3 v=C*mix(vec3(.54,.59,.72),vec3(1.14,1.07,.99),light);
v+=vec3(.99,.79,.52)*rim*.45+pow(max(0.,dot(n,normalize(l+e))),32.)*max(S,0.)*.45;
if(S<0.)v=C*(-S);color=vec4(v,1.);
}"""
POST = """#version 330
uniform sampler2D pic,dep;
out vec4 color;
void main(){
vec2 sz=textureSize(pic,0);vec2 uv=gl_FragCoord.xy/sz;
float z=texture(dep,uv).r;vec3 col=texture(pic,uv).rgb;
float ao=0.;float edge=0.;
for(int i=0;i<8;i++){
float a=float(i)*2.39996;vec2 d=vec2(cos(a),sin(a))/sz;
float delta=(z-texture(dep,uv+d*(3.+float(i)*1.45)).r)/max(.0001,1.-z);
ao+=smoothstep(.002,.045,delta)*(1.-smoothstep(.13,.65,delta));
float diff=(z-texture(dep,uv+d*1.6).r)/max(.0001,1.-z);
edge=max(edge,smoothstep(.018,.075,diff));}
col*=1.-.034*ao-.34*edge;
col*=1.04-.34*dot(uv-.5,uv-.5);
color=vec4(col,1.);}
"""


class Stage:
    def __init__(self, width=1080):
        self.size = (width, width * 16 // 9)
        self.ctx = c = gl.create_standalone_context(
            **({"backend": "egl"} if sys.platform.startswith("linux") else {})
        )
        self.prog = c.program(vertex_shader=VS, fragment_shader=FS)
        self.cache = {}
        self.groups = {}
        self.col = c.texture(self.size, 3)
        self.dep = c.depth_texture(self.size)
        self.dep.compare_func = ""
        self.f = c.framebuffer([self.col], self.dep)
        self.out = c.simple_framebuffer(self.size)
        post = c.program(
            vertex_shader="#version 330\nvoid main(){vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(a*2.-1.,0,1);}",
            fragment_shader=POST,
        )
        post["dep"] = 1
        self.post = c.vertex_array(post, [])

    def add(self, k, p, size, col, R=I, s=0.14):
        mat = R * np.array(size)
        self.groups.setdefault(k, []).append([*mat.T.ravel(), *p, *rgb(col), s])

    def ball(self, p, size, col, R=I, s=0.14):
        self.add("ball", p, size, col, R, s)

    def box(self, p, size, col, R=I, s=0.1, hard=False):
        self.add("box" if hard else "soft", p, np.array(size) * 0.5, col, R, s)

    def cyl(self, p, r, h, col, R=I, s=0.3):
        self.add("cyl", p, (r, h / 2, r), col, R, s)

    def rod(self, a, b, r, col, s=0.2):
        a, b = map(np.array, (a, b))
        n = unit(b - a)
        u = unit(np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]))
        self.cyl(
            (a + b) / 2,
            r,
            max(0.001, np.linalg.norm(a - b)),
            col,
            np.stack([u, n, np.cross(u, n)], 1),
            s,
        )

    def path(self, points, r, col, s=0.2):
        for a, b in zip(points, points[1:]):
            self.rod(a, b, r, col, s)
        for a in points[1:-1]:
            self.ball(a, r, col, s=s)

    def shoot(self, eye, target, fov=38, bg="20384a"):
        c = self.ctx
        eye = np.array(eye)
        z = unit(eye - target)
        x = unit(np.cross([0, 1, 0], z))
        y = np.cross(z, x)
        view = np.eye(4)
        view[:3, :3] = np.stack([x, y, z])
        view[:3, 3] = -view[:3, :3] @ eye
        f = 1 / tan(radians(fov / 2))
        proj = np.array(
            [
                [f * 16 / 9, 0, 0, 0],
                [0, f, 0, 0],
                [0, 0, -1.002, -0.1001],
                [0, 0, -1, 0],
            ]
        )
        self.vp = proj @ view
        self.prog["vp"].write(self.vp.T.astype("f4").tobytes())
        self.prog["eye"] = tuple(eye)
        self.prog["keyLight"] = tuple(getattr(self, "light", (-0.55, 0.86, 0.58)))
        self.f.use()
        self.f.clear(*rgb(bg))
        c.enable(gl.DEPTH_TEST)
        for k, rows in self.groups.items():
            if k not in self.cache:
                verts, idx = mesh(k)
                buf = c.buffer(reserve=64 * 3000)
                vao = c.vertex_array(
                    self.prog,
                    [
                        (c.buffer(verts), "3f 3f", "pos", "normal"),
                        (
                            buf,
                            "3f 3f 3f 3f 3f 1f /i",
                            "u",
                            "v",
                            "w",
                            "center",
                            "tint",
                            "shine",
                        ),
                    ],
                    c.buffer(idx),
                )
                self.cache[k] = vao, buf
            vao, buf = self.cache[k]
            buf.write(np.array(rows, "f4"))
            vao.render(instances=len(rows))
        self.groups.clear()
        c.disable(gl.DEPTH_TEST)
        self.out.use()
        self.col.use(0)
        self.dep.use(1)
        self.post.render(vertices=3)
        return Image.frombytes("RGB", self.size, self.out.read(), "raw", "RGB", 0, -1)
