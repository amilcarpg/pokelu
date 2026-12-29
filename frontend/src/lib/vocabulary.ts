// Sinónimos por dimensión. El catálogo determina qué valores están disponibles.
export const synonyms: Record<string, Record<string, string[]>> = {
  colors: {
    rosa: ['rosado', 'rosada', 'color rosa'], azul: ['azulado', 'azulada', 'color azul'],
    amarillo: ['amarilla', 'amarillento', 'color amarillo'], rojo: ['roja', 'color rojo'],
    marrón: ['café', 'castaño'], morado: ['violeta', 'morado', 'morada', 'púrpura'],
    blanco: ['blanca'], negro: ['negra'], gris: ['grisáceo'], verde: ['verdoso']
  },
  types: {
    aire: ['volador', 'viento', 'tipo aire'], agua: ['acuático', 'acuática', 'tipo agua'],
    planta: ['vegetal', 'hierba'], fuego: ['llama', 'llamas'], eléctrico: ['electricidad', 'rayo'],
    roca: ['piedra'], tierra: ['suelo'], volador: ['vuela', 'voladora'], bicho: ['insecto'],
    veneno: ['venenoso', 'tóxico'], fantasma: ['espectro'], hielo: ['helado'],
    psíquico: ['mental'], lucha: ['luchador'], acero: ['metal'], hada: ['mágico']
  },
  animals: {
    ave: ['pájaro', 'pajarito', 'pájara', 'pollito'], gato: ['felino', 'gata', 'gatito', 'gatita', 'michi'],
    conejo: ['conejito', 'coneja', 'conejita'], caballo: ['equino', 'yegua', 'poni'],
    perro: ['can', 'perrito', 'cachorro'], tortuga: ['tortuguita'], ratón: ['ratoncito'],
    serpiente: ['culebra'], pez: ['pececito'], zorro: ['zorrito']
  },
  traits: {
    alas: ['volador', 'alada', 'alado', 'con alas', 'vuela'], bigotes: ['bigote', 'con bigotes', 'bigotudo'],
    'orejas largas': ['orejudo', 'orejuda', 'con orejas largas'], 'orejas en punta': ['orejas puntiagudas'],
    esférica: ['redondo', 'redonda', 'circular', 'forma redonda', 'bolita'], pico: ['con pico'],
    plumas: ['plumaje', 'emplumado'], cuernos: ['cuerno', 'con cuernos'],
    cola: ['rabo', 'con cola'], caparazón: ['coraza', 'con caparazón']
  },
  habitat: {
    bosque: ['bosques', 'arboleda', 'entre árboles'], costa: ['playa', 'litoral', 'junto al mar'],
    pradera: ['prado', 'pastizal', 'pasto'], caverna: ['cueva'], montaña: ['monte'],
    ciudad: ['urbano'], mar: ['océano'], 'orilla del agua': ['ribera', 'orilla']
  },
  evolutionStage: {
    'sin evolución': ['no evoluciona', 'única etapa', 'sin evoluciones'],
    primera: ['inicial', 'primera etapa', 'base'], intermedia: ['etapa intermedia'],
    final: ['última etapa', 'evolución final']
  },
  special: {
    ninguno: ['ninguna', 'común', 'sin condición especial'], legendario: ['legendaria', 'leyenda'],
    mítico: ['mítica', 'mito']
  },
  size: {
    pequeño: ['pequeña', 'chico', 'chica', 'pequeñito', 'chiquito', 'peque'],
    mediano: ['mediana', 'medio', 'tamaño medio'], grande: ['gran tamaño'], gigante: ['gigantesco', 'enorme']
  }
}
