import './progressive-blur.css'

/**
 * Exponential blur ramp (Craftwork Blank), in three bands. Each band re-blurs the moving page
 * every frame; the reference's eight took desktop panning from ~126 to ~96 fps for a ramp that looks the same.
 */
const BLUR_PX = [1.4, 5.6, 22.4] as const

function maskForLayer(index: number, total: number): string {
  const step = 100 / total
  if (index === total - 1) {
    return `linear-gradient(to bottom, transparent ${index * step}%, black 100%)`
  }
  return `linear-gradient(to bottom, transparent ${index * step}%, black ${(index + 1) * step}%, black ${(index + 2) * step}%, transparent ${(index + 3) * step}%)`
}

type ProgressiveBlurProps = {
  /** Fixed to the viewport (landing) vs absolute to a relative parent (drawer). */
  mode?: 'fixed' | 'absolute'
  className?: string
}

/**
 * Bottom-edge progressive blur: content softens as it scrolls under the edge.
 * Pointer-events none — does not block clicks, focus, or scrolling.
 */
export function ProgressiveBlur({
  mode = 'fixed',
  className = '',
}: ProgressiveBlurProps) {
  return (
    <div
      className={['progressive-blur', `is-${mode}`, className]
        .filter(Boolean)
        .join(' ')}
      data-slot="progressive-blur"
      data-position="bottom"
      aria-hidden="true"
    >
      <div
        className="progressive-blur-edge"
        data-slot="progressive-blur-edge"
        data-edge="bottom"
      >
        {BLUR_PX.map((blur, index) => {
          const mask = maskForLayer(index, BLUR_PX.length)
          return (
            <div
              key={blur}
              className="progressive-blur-layer"
              style={{
                zIndex: index + 1,
                backdropFilter: `blur(${blur}px)`,
                WebkitBackdropFilter: `blur(${blur}px)`,
                maskImage: mask,
                WebkitMaskImage: mask,
              }}
            />
          )
        })}
      </div>
    </div>
  )
}
