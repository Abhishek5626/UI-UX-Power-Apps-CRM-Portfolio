/* The About ball as liquid chrome: one tiny WebGL1 quad (96px backing, shown at 19px like adamperlis.com's 96px x .2 canvas).
   His is Paper's liquid-metal shader: light/dark stripes bent by noise, red and blue pulled apart at the edges. This is our own
   take on that look on a sphere, in the studio palette. It draws only while the section is on screen and the tab is visible.
   Returns a cleanup. Sets data-on on the canvas while it works; without it the CSS ball shows (no WebGL, lost context, reduced motion). */
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}'
const FS = `precision mediump float;
varying vec2 v;uniform float t;
vec3 env(vec3 d,float k){
  float h=fract((d.y*.8+d.x*.55+.08*sin(d.x*4.+t*.8)+.06*sin(d.y*5.-t*.6))*.72-t*.06+k);
  vec3 c=mix(vec3(1.),vec3(.91,.89,1.),smoothstep(.12,.3,h));
  c=mix(c,mix(vec3(.3,.29,.46),vec3(.08,.08,.15),smoothstep(.36,.6,h)),smoothstep(.33,.38,h));
  c=mix(c,vec3(.56,.66,1.),smoothstep(.74,.86,h));
  c=mix(c,vec3(1.,.86,.94),smoothstep(.86,.93,h));
  return mix(c,vec3(1.),smoothstep(.95,1.,h));
}
void main(){
  vec2 q=v/.94;float r=length(q);
  float a=1.-smoothstep(1.-2.5/48.,1.,r);
  if(a<=0.){gl_FragColor=vec4(0.);return;}
  vec3 n=vec3(q,sqrt(max(1.-r*r,0.)));
  n.xy+=.16*vec2(sin(q.y*3.1+t*.7)+sin(q.x*2.3-t*.5),cos(q.x*2.7-t*.6)+sin(q.y*1.9+t*.4))*n.z;
  n=normalize(n);
  vec3 R=reflect(vec3(0.,0.,-1.),n);
  float f=1.-n.z;
  vec3 c=vec3(env(R,.04*f).r,env(R,0.).g,env(R,-.05*f).b);
  c=mix(c,vec3(.42,.42,.58),.5*pow(f,2.5));
  c*=.84+.2*n.z;
  c+=pow(max(dot(R,normalize(vec3(-.45,.65,.62))),0.),90.)*1.2;
  gl_FragColor=vec4(min(c,1.)*a,a);
}`

export function chromeBall(cv: HTMLCanvasElement, watch: Element) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return () => {}
  cv.width = cv.height = 96
  let gl: WebGLRenderingContext | null = null, tu: WebGLUniformLocation | null = null, raf = 0, near = false, t0 = performance.now()
  const init = () => {
    gl = cv.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true })
    if (!gl) return false
    const sh = (k: number, s: string) => { const o = gl!.createShader(k)!; gl!.shaderSource(o, s); gl!.compileShader(o); return o }
    const pr = gl.createProgram()!
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr)
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return false
    gl.useProgram(pr)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    tu = gl.getUniformLocation(pr, 't')
    cv.dataset.on = ''
    return true
  }
  const frame = (now: number) => { gl!.uniform1f(tu, (now - t0) / 1000 + 3); gl!.drawArrays(gl!.TRIANGLES, 0, 3); raf = requestAnimationFrame(frame) }
  const sync = () => { cancelAnimationFrame(raf); raf = 0; if (near && !document.hidden && 'on' in cv.dataset) raf = requestAnimationFrame(frame) }
  const lost = (e: Event) => { e.preventDefault(); delete cv.dataset.on; sync() }
  const back = () => { if (init()) sync() }
  if (!init()) return () => {}
  const io = new IntersectionObserver(([e]) => { near = e.isIntersecting; sync() })
  io.observe(watch)
  document.addEventListener('visibilitychange', sync); cv.addEventListener('webglcontextlost', lost); cv.addEventListener('webglcontextrestored', back)
  return () => { io.disconnect(); cancelAnimationFrame(raf); document.removeEventListener('visibilitychange', sync); cv.removeEventListener('webglcontextlost', lost); cv.removeEventListener('webglcontextrestored', back) }
}
