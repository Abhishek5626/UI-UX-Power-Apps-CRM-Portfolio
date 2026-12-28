# Final-still wrapper for city.py: same scene + render, minus the s4 every-4th-pixel material probe of nike / my_work / starbucks.
# Why: with the density pass the scene has ~17.7k objects and scene.ray_cast walks every object per call, so that probe
# (270k rays at 2400x1800) ran > 1 h on one core and the starbucks final never reached the render (28 Dec). The probe only feeds
# the .json measure file. Use exactly like city.py:  blender -b -P city_final.py -- <out.png> <samples> <camera> [...]
import os
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'city.py')
src = open(P, encoding='utf-8').read()
OLD = "    if key in ('nike', 'my_work', 'starbucks'):   # s4"
assert src.count(OLD) == 1, 'city.py s4 probe line changed: update city_final.py'
exec(compile(src.replace(OLD, "    if False:   # city_final.py: s4 probe skipped"), P, 'exec'), {'__name__': '__main__', '__file__': P})
