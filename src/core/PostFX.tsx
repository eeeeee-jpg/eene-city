import {
  Bloom,
  BrightnessContrast,
  HueSaturation,
  EffectComposer,
  N8AO,
  Noise,
  Outline,
  SMAA,
  ToneMapping,
  Vignette,
} from '@react-three/postprocessing'
import { BlendFunction, KernelSize, ToneMappingMode } from 'postprocessing'
import { DoubleSide, type Material } from 'three'
import { useEnvironmentStore } from '../stores/environmentStore'
import { useOutlineStore } from '../stores/outlineStore'
import type { Tier } from './quality'

/**
 * 후처리. 순서는 docs/style-bible.md를 따르되 SMAA만 맨 끝이다.
 * 안티에일리어싱은 톤매핑이 끝난 최종 밝기에서 경계를 찾아야 정확하다.
 * 컬러 그레이딩 LUT는 .cube 파일이 생기면 ToneMapping 뒤의 채도·대비 보정을 대신한다.
 */
export function PostFX({ tier }: { tier: Tier }) {
  const saturation = useEnvironmentStore((s) => s.env.saturation)
  const contrast = useEnvironmentStore((s) => s.env.contrast)
  // 외곽선은 EffectComposer 의 autoClear 를 꺼야 그려진다
  // 열 수 있는 건물의 실루엣을 따라 깜빡이는 선. 색을 지키려고 톤매핑 뒤에 둔다
  const glowing = useOutlineStore((s) => s.objects)
  const tint = getComputedStyle(document.documentElement)
    .getPropertyValue('--beacon')
    .trim()
  const outline = (
    <Outline
      // 한쪽 면만 있는 벽이 뒤에서 보이면 윤곽 안에 구멍이 나 선이 생긴다. 양면으로 그린다
      ref={(e) => {
        const mask = (
          e as unknown as { maskPass?: { overrideMaterial?: Material } } | null
        )?.maskPass?.overrideMaterial
        if (mask) mask.side = DoubleSide
      }}
      selection={glowing}
      blendFunction={BlendFunction.SCREEN}
      edgeStrength={8}
      pulseSpeed={0.45}
      visibleEdgeColor={tint}
      hiddenEdgeColor={tint}
      blur
      kernelSize={KernelSize.SMALL}
    />
  )
  // 조건부 자식을 섞으면 EffectComposer가 깨질 수 있어 단계별로 통째로 나눈다
  if (tier === 'low') {
    return (
      <EffectComposer multisampling={0} autoClear={false}>
        <Bloom luminanceThreshold={0.9} intensity={0.3} mipmapBlur />
        <ToneMapping mode={ToneMappingMode.AGX} />
        <HueSaturation saturation={saturation} />
        <BrightnessContrast contrast={contrast} />
        {outline}
        <Vignette offset={0.3} darkness={0.4} />
      </EffectComposer>
    )
  }
  return (
    <EffectComposer multisampling={0} autoClear={false}>
      {/* 구운 AO와 겹치므로 약하게. 움직이는 물체의 접지감용이다 */}
      <N8AO aoRadius={0.5} intensity={1} quality="medium" />
      <Bloom luminanceThreshold={0.9} intensity={0.3} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.AGX} />
      <HueSaturation saturation={saturation} />
      <BrightnessContrast contrast={contrast} />
      {outline}
      <Vignette offset={0.3} darkness={0.4} />
      <Noise opacity={0.03} />
      <SMAA />
    </EffectComposer>
  )
}
