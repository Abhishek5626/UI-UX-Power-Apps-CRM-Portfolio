import { useLayoutEffect, useState } from 'react'
import { ShaderMount, getShaderColorFromString } from '@paper-design/shaders-react'
import { defaultObjectSizing, liquidMetalFragmentShader, LiquidMetalShapes, ShaderFitOptions, toProcessedLiquidMetal } from '@paper-design/shaders'

// The intro window's outline flows like liquid, as adamperlis.com does it (user, 22 Dec): a slow sine warp of where
// the shader reads its mask, so the edge, its bright rim and the stripes all move together. 0.007 (peak 0.0105) of the canvas is
// ~6 px on a 640 px card, a fifth of the bezel so the screen never shows past it, inside the mask's 6.5% margin, so a bulge never clips.
const FROM = 'vec2 uv = v_imageUV;'
const WARP = `vec2 uv = v_imageUV + .007 * vec2(
    sin(v_imageUV.y * 5.2 + u_time * 1.1) + .5 * sin(v_imageUV.y * 9.4 - u_time * 1.5),
    cos(v_imageUV.x * 4.7 - u_time * .95) + .5 * cos(v_imageUV.x * 8.3 + u_time * 1.3));`
const shader = liquidMetalFragmentShader.replace(FROM, WARP)
// A library update that renames the line would silently drop the wobble.
if (import.meta.env.DEV && shader === liquidMetalFragmentShader) console.error('WobbleMetal: shader line not found')

type Props = {
  image: string; ready?: string; colorTint: string; shiftRed: number; shiftBlue: number; angle: number; speed: number
  repetition: number; softness: number; distortion: number; contour: number
}

/** LiquidMetal (paper-design) with the warp above; same props, image mode only. */
export function WobbleMetal({ image, ready, colorTint, shiftRed, shiftBlue, angle, speed, repetition, softness, distortion, contour }: Props) {
  const [processed, setProcessed] = useState<string | undefined>(ready)
  useLayoutEffect(() => {
    if (ready) return
    let live = true, url = ''
    toProcessedLiquidMetal(image).then((r) => live && setProcessed((url = URL.createObjectURL(r.pngBlob))))
    return () => { live = false; if (url) URL.revokeObjectURL(url) }
  }, [image, ready])
  if (!processed) return null
  return (
    <ShaderMount
      width="100%"
      height="100%"
      speed={speed}
      fragmentShader={shader}
      mipmaps={['u_image']}
      uniforms={{
        u_colorBack: getShaderColorFromString('#00000000'),
        u_colorTint: getShaderColorFromString(colorTint),
        u_image: processed,
        u_contour: contour,
        u_distortion: distortion,
        u_softness: softness,
        u_repetition: repetition,
        u_shiftRed: shiftRed,
        u_shiftBlue: shiftBlue,
        u_angle: angle,
        u_isImage: true,
        u_shape: LiquidMetalShapes.diamond,
        u_fit: ShaderFitOptions[defaultObjectSizing.fit],
        u_scale: 1,
        u_rotation: 0,
        u_offsetX: 0,
        u_offsetY: 0,
        u_originX: 0.5,
        u_originY: 0.5,
        u_worldWidth: 0,
        u_worldHeight: 0,
      }}
    />
  )
}
