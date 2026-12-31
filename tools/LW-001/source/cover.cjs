// SPDX-License-Identifier: MIT
const sharp=require('sharp'),fs=require('fs')
let logo=fs.readFileSync('Lunar-Works-Horizontal.svg','utf8').replace(/<svg[^>]*>|<\/svg>/g,'')
let print='<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024"><g opacity=".79" transform="matrix(.345 -.137 .217 .228 620 464)">'+logo+'<text x="605" y="284" text-anchor="middle" font-family="Arial" font-weight="bold" font-size="63" letter-spacing="9">LW-001 F1C</text></g></svg>'
sharp('base.png').composite([{input:Buffer.from(print),blend:'multiply'}]).png().toFile('../docs/LW-001F1C-Cover.png').then(({size})=>sharp('../docs/LW-001F1C-Cover.png').resize(690).toFile('cover.png'))
