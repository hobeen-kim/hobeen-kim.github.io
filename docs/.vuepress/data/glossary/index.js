import isobus from './isobus.js'
import db from './db.js'
import oauth from './oauth.js'
import keycloak from './keycloak.js'
import security from './security.js'

export const glossaries = { isobus, db, oauth, keycloak, security }

// 같은 사전을 여러 스터디가 함께 쓸 수 있다. 팝업의 "용어 사전에서 보기"는 id가 같은 첫 항목의 page로 간다
export const glossaryScopes = [
  { id: 'isobus', prefix: '_study/isobus/', page: '/study/isobus/appendix-glossary' },
  { id: 'db', prefix: '_study/database/', page: '/study/database/appendix-glossary' },
  { id: 'db', prefix: '_study/db-optimization/', page: '/study/database/appendix-glossary' },
  { id: 'oauth', prefix: '_study/oauth/', page: '/study/oauth/appendix-glossary' },
  { id: 'keycloak', prefix: '_study/keycloak/', page: '/study/keycloak/appendix-glossary' },
  { id: 'security', prefix: '_study/security/', page: '/study/security/appendix-glossary' },
]

const STUDY_NAMES = {
  database: '데이터베이스',
  'db-optimization': 'DB 성능 최적화',
  oauth: 'OAuth',
  keycloak: 'Keycloak',
  security: '보안',
}

// from: 링크를 보여 주는 페이지 경로. 다른 스터디의 장을 가리키면 스터디 이름을 앞에 붙인다
export const seeLabel = (path, from = '') => {
  const parts = path.split('/').filter(Boolean)
  const slug = parts.at(-1) ?? ''
  const study = parts[0] === 'study' ? parts[1] : ''
  const fromParts = from.split('/').filter(Boolean)
  const fromStudy = fromParts[0] === 'study' ? fromParts[1] : ''
  const prefix = study && fromStudy && study !== fromStudy && STUDY_NAMES[study] ? `${STUDY_NAMES[study]} ` : ''
  const chapter = /^(\d+)/.exec(slug)
  if (chapter) return `${prefix}${Number(chapter[1])}장에서 자세히`
  return slug.startsWith('appendix') ? `${prefix}부록에서 자세히` : `${prefix}자세히 보기`
}
