import '../css/style.css'
import 'bootstrap/dist/css/bootstrap.min.css';
import { uploader } from './components/uploader.js'
import { evaluationTable } from './components/evaluationTable.js'

import 'bootstrap'
import Alpine from 'alpinejs'
import intersect from '@alpinejs/intersect'

window.Alpine = Alpine

Alpine.plugin(intersect)
Alpine.data('uploader', uploader)
Alpine.data('evaluationTable', evaluationTable)

Alpine.start()

