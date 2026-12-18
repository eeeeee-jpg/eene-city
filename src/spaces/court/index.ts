import { SPACE_TEXT } from '../../data/spaces'
import type { Space } from '../contract'
import { COURT_LIGHTMAP, COURT_MODEL, CourtScene } from './CourtScene'

const court: Space = {
  id: 'court',
  ...SPACE_TEXT.court,
  portfolio: 'love-court',
  assets: [COURT_MODEL, COURT_LIGHTMAP],
  Scene: CourtScene,
}

export default court
