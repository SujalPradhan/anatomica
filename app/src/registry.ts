import { Box3, Vector3 } from 'three'

export interface SceneRegistry {
  getPartBox: (id: string) => Box3 | null
  home: { center: Vector3; radius: number; box: Box3; pts: Vector3[] }
  groundY: number
  explodeT: number
  spreadPts: Vector3[]
}

export const registry: SceneRegistry = {
  getPartBox: () => null,
  home: { center: new Vector3(0, 1, 0), radius: 1, box: new Box3(new Vector3(-1, 0, -1), new Vector3(1, 2, 1)), pts: [] },
  groundY: 0,
  explodeT: 0,
  spreadPts: [],
}
