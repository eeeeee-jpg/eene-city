import { Color, type Material, Mesh, MeshStandardMaterial, type Object3D } from 'three'

/**
 * 외벽을 칠한다. 벽돌이나 돌 텍스처의 색은 빼고 명암(줄눈, 요철)만 남겨 그 위에 칠 색을 입힌다.
 * colors: 재질 이름 → 칠 색. 구운 빛(라이트맵)은 그대로 받는다
 */
export function paintIn(root: Object3D, colors: Record<string, string>) {
  const done = new Set<Material>()
  root.traverse((obj) => {
    if (!(obj instanceof Mesh)) return
    for (const m of [obj.material].flat() as Material[]) {
      const hex = colors[m.name]
      if (!hex || done.has(m) || !(m instanceof MeshStandardMaterial)) continue
      done.add(m)
      const paint = { value: new Color(hex) }
      m.color.set('#fff')
      m.onBeforeCompile = (shader) => {
        shader.uniforms.uPaint = paint
        shader.fragmentShader = shader.fragmentShader
          .replace('#include <common>', '#include <common>\nuniform vec3 uPaint;')
          .replace(
            '#include <map_fragment>',
            `#include <map_fragment>
{
  float shade = dot(diffuseColor.rgb, vec3(0.33));
  diffuseColor.rgb = uPaint * clamp(0.45 + shade * 1.3, 0.0, 1.15);
}`,
          )
      }
      m.customProgramCacheKey = () => `paint-${hex}`
      m.needsUpdate = true
    }
  })
}
