import { model } from '../web/models.js';
export async function build({ THREE }) { for (const id of ['dining_table', 'small_wooden_table_01', 'WoodenTable_01', 'electric_stove', 'hanging_industrial_lamp']) { const g = await model(THREE, id); console.error('SIZE', id, g.userData.size.toArray().map(v => v.toFixed(2)).join(' x ')); } }
