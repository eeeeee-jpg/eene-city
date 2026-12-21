import { SPACE_TEXT } from '../../data/spaces'
import type { Space } from '../contract'
import { CINEMA_LIGHTMAP, CINEMA_MODEL, CinemaScene } from './CinemaScene'

const cinema: Space = {
  id: 'cinema',
  ...SPACE_TEXT.cinema,
  portfolio: 'alien-friend',
  assets: [CINEMA_MODEL, CINEMA_LIGHTMAP],
  Scene: CinemaScene,
}

export default cinema
