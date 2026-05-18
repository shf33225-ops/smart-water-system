import api from './index'

/**
 * 创建方案会话
 */
export function createSchemeSession(data) {
  return api({
    url: '/scheme/sessions',
    method: 'post',
    data
  })
}

/**
 * 获取会话列表
 */
export function getSchemeSessions(params = {}) {
  return api({
    url: '/scheme/sessions',
    method: 'get',
    params
  })
}

/**
 * 获取会话详情
 */
export function getSchemeSession(sessionId) {
  return api({
    url: `/scheme/sessions/${sessionId}`,
    method: 'get'
  })
}

/**
 * 与会话对话（核心接口）
 */
export function chatWithSession(sessionId, message) {
  return api({
    url: `/scheme/sessions/${sessionId}/chat`,
    method: 'post',
    data: { message }
  })
}

/**
 * 获取会话参数列表
 */
export function getSessionParameters(sessionId) {
  return api({
    url: `/scheme/sessions/${sessionId}/parameters`,
    method: 'get'
  })
}

/**
 * 添加会话参数
 */
export function addSessionParameter(sessionId, data) {
  return api({
    url: `/scheme/sessions/${sessionId}/parameters`,
    method: 'post',
    data
  })
}

/**
 * 获取方案列表
 */
export function getSchemes(params = {}) {
  return api({
    url: '/scheme/schemes',
    method: 'get',
    params
  })
}

/**
 * 获取方案详情
 */
export function getScheme(schemeId) {
  return api({
    url: `/scheme/schemes/${schemeId}`,
    method: 'get'
  })
}
