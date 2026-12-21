import { Stage } from '../../core/Stage'
import { VENDING_ROOM } from '../../data/environment'
import { VendingHud } from '../../spaces/vending/VendingHud'
import { VendingScene } from '../../spaces/vending/VendingScene'
import { useEnvironmentStore } from '../../stores/environmentStore'

/**
 * ?sandbox=vending — 초콜릿 자판기. 걷지 않고 프로젝트만 바로 뽑아 본다.
 * 초콜릿을 고르고 다이얼을 돌리면 그 프로젝트의 내용이 열린다.
 */
useEnvironmentStore.setState({ env: VENDING_ROOM })

export default function VendingSandbox() {
  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Stage>
        <VendingScene />
      </Stage>
      <VendingHud />
    </div>
  )
}
