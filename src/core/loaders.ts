import type { useGLTF } from '@react-three/drei'
import type { WebGLRenderer } from 'three'
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js'

// 디코더 워커를 하나만 띄운다. public/basis/는 pnpm assets가 채운다
const ktx2 = new KTX2Loader().setTranscoderPath('/basis/')
let ready = false

type ExtendLoader = NonNullable<Parameters<typeof useGLTF>[3]>

/** useGLTF의 4번째 인자. KTX2 텍스처를 읽게 한다 */
export function withKTX2(gl: WebGLRenderer): ExtendLoader {
  return (loader) => {
    if (!ready) {
      ktx2.detectSupport(gl)
      ready = true
    }
    // drei는 three-stdlib의 GLTFLoader라 타입이 다르지만 같은 인터페이스다
    loader.setKTX2Loader(ktx2 as never)
  }
}
