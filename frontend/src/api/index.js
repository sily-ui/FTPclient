/**
 * API模块入口
 */

import * as connection from './connection'
import * as directory from './directory'
import * as file from './file'
import * as statistics from './statistics'
import * as transfer from './transfer'

export default {
  connection,
  directory,
  file,
  statistics,
  transfer
}
