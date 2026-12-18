import {
  Bloom,
  BrightnessContrast,
  HueSaturation,
  EffectComposer,
  N8AO,
  Noise,
  SMAA,
  ToneMapping,
  Vignette,
} from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { useEnvironmentStore } from '../stores/environmentStore'
import type { Tier } from './quality'

/**
 * 후처리. 순서는 docs/style-bible.md를 따르되 SMAA만 맨 끝이다.
 * 안티에일리어싱은 톤매핑이 끝난 최종 밝기에서 경계를 찾아야 정확하다.
 * 컬러 그레이딩 LUT는 .cube 파일이 생기면 ToneMapping 뒤의 채도·대비 보정을 대신한다.
 */
export function PostFX({ tier }: { tier: Tier }) {
  const saturation = useEnvironmentStore((s) => s.env.saturation)
  const contrast = useEnvironmentStore((s) => s.env.contrast)
  // 조건부 자식을 섞으면 EffectComposer가 깨질 수 있어 단계별로 통째로 나눈다
  if (tier === 'low') {
    return (
      <EffectComposer multisampling={0}>
        <Bloom luminanceThreshold={0.9} intensity={0.3} mipmapBlur />
        <ToneMapping mode={ToneMappingMode.AGX} />
        <HueSaturation saturation={saturation} />
        <BrightnessContrast contrast={contrast} />
        <Vignette offset={0.3} darkness={0.4} />
      </EffectComposer>
    )
  }
  return (
    <EffectComposer multisampling={0}>
      {/* 구운 AO와 겹치므로 약하게. 움직이는 물체의 접지감용이다 */}
      <N8AO aoRadius={0.5} intensity={1} quality="medium" />
      <Bloom luminanceThreshold={0.9} intensity={0.3} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.AGX} />
      <HueSaturation saturation={saturation} />
      <BrightnessContrast contrast={contrast} />
      <Vignette offset={0.3} darkness={0.4} />
      <Noise opacity={0.03} />
      <SMAA />
    </EffectComposer>
  )
}
