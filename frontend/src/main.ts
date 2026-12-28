import '@fontsource-variable/fredoka'
import '@fontsource-variable/nunito'
import './style.css'
import { mount } from 'svelte'
import App from './App.svelte'

mount(App, { target: document.getElementById('app')! })
