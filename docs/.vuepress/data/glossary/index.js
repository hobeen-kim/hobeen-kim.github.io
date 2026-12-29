// 본문에 점선을 긋는 플러그인(빌드할 때)과 용어 사전 쪽(GlossaryList)이 쓴다.
// 모든 쪽에 실리는 부품에서는 부르지 않는다. 사전이 통째로 app.js에 들어가 모든 쪽이 무거워진다
import isobus from './isobus.js'
import db from './db.js'
import oauth from './oauth.js'
import keycloak from './keycloak.js'
import security from './security.js'
import infosecEngineer from './infosec-engineer.js'
import smartAgriculture from './smart-agriculture.js'
import kubernetes from './kubernetes.js'

export const glossaries = {
  isobus,
  db,
  oauth,
  keycloak,
  security,
  'infosec-engineer': infosecEngineer,
  'smart-agriculture': smartAgriculture,
  kubernetes,
}

export { glossaryScopes, seeLabel } from './scopes.js'
