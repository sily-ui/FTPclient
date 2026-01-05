/**
 * 表单验证工具
 */

/**
 * 验证主机地址
 * @param {string} host - 主机地址
 * @returns {boolean} 是否有效
 */
export function validateHost(host) {
  if (!host) return false

  // IP地址格式
  const ipPattern = /^(\d{1,3}\.){3}\d{1,3}$/

  // 域名格式
  const domainPattern = /^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$/

  return ipPattern.test(host) || domainPattern.test(host)
}

/**
 * 验证端口号
 * @param {number} port - 端口号
 * @returns {boolean} 是否有效
 */
export function validatePort(port) {
  const portNum = Number(port)
  return Number.isInteger(portNum) && portNum >= 1 && portNum <= 65535
}

/**
 * 验证表单数据
 * @param {Object} formData - 表单数据
 * @param {Object} rules - 验证规则
 * @returns {Object} { valid: boolean, errors: object }
 */
export function validateForm(formData, rules) {
  const errors = {}
  let valid = true

  for (const field in rules) {
    const rule = rules[field]
    const value = formData[field]

    // 必填验证
    if (rule.required && !value) {
      errors[field] = rule.message || `${field}不能为空`
      valid = false
      continue
    }

    // 类型验证
    if (rule.type && value) {
      if (rule.type === 'number' && isNaN(value)) {
        errors[field] = `${field}必须是数字`
        valid = false
      } else if (rule.type === 'string' && typeof value !== 'string') {
        errors[field] = `${field}必须是字符串`
        valid = false
      }
    }

    // 范围验证
    if (rule.min !== undefined && value < rule.min) {
      errors[field] = `${field}不能小于${rule.min}`
      valid = false
    }

    if (rule.max !== undefined && value > rule.max) {
      errors[field] = `${field}不能大于${rule.max}`
      valid = false
    }

    // 自定义验证
    if (rule.validator && value) {
      const result = rule.validator(value)
      if (!result) {
        errors[field] = rule.message || `${field}格式不正确`
        valid = false
      }
    }
  }

  return { valid, errors }
}
