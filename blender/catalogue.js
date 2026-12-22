// Pour ajouter un essai, insère par exemple ce bloc avant le dernier `];` puis recharge index.html :
// {
//   modele: "Nouveau modèle", effort: "high", dossier: "essai_3/renders", blend: "essai_3/scene.blend",
//   prompt: null, // Texte exact envoyé au modèle, s'il est disponible.
//   dureeSecondes: null, tokensEntree: null, tokensCacheLus: null, tokensSortie: null,
//   creditsCopilot: null, triangles: null,
// },
// Chemins relatifs à index.html. Le dossier contient front.png, hero.png, side.png,
// back.png et face.png (portrait). Utilise null pour une mesure inconnue, jamais 0.
// Hors Copilot, indique coutUSD au lieu de creditsCopilot.
// Facultatif : les cadrages retirent les marges transparentes en pixels [x, y, largeur, hauteur].
// Sans cadrages, les images sont affichées en entier.
// Facultatif : animations alimente l'onglet Animations. Le dossier contient walk.mp4, run.mp4,
// light_01.mp4, light_02.mp4, heavy.mp4 et combo.mp4, à 30 images par seconde.
//   animations: { dossier: "essai_3_anim/previews", blend: "essai_3_anim/scene.blend", etat: "terminé", effort: "high",
//     dureeSecondes: null, tokensEntree: null, tokensCacheLus: null, tokensSortie: null, creditsCopilot: null },
const essais = [
  {
    modele: "Claude Opus 5.5",
    prompt: "/blender-director je veux que tu modeles ce personne /Users/christian/Downloads/lame.png  reste au plus proche de la maquette, itere tant qu'on est loin de la maquette. Envoi un screenshot pour tous les X temps pour suivre l'évolution que t fais",
    effort: "medium",
    dossier: "orc_blademaster/renders",
    blend: "orc_blademaster/orc_blademaster.blend",
    dureeSecondes: 712.445,
    tokensEntree: 2958148,
    tokensCacheLus: 2834466,
    tokensSortie: 72595,
    creditsCopilot: 263.69502,
    triangles: 283031,
    cadrages: {
      front: [83, 61, 534, 796],
      side: [152, 61, 342, 796],
      back: [83, 61, 534, 796],
      hero: [60, 260, 567, 840],
    },
  },
  {
    modele: "GPT-6.3 Astra",
    prompt: "/creature-artist fait le meme personnage mais maintenant avec Astra, pareil suit l'évolution de la modelisation",
    effort: "xhigh",
    dossier: "orc_blademaster_astra/renders/03",
    blend: "orc_blademaster_astra/Maitre_des_Lames.blend",
    dureeSecondes: 859.962,
    tokensEntree: 6481490,
    tokensCacheLus: 6301724,
    tokensSortie: 42161,
    creditsCopilot: 600.34376,
    triangles: 74276,
    note: "la durée, les tokens et le coût incluent l’installation de Blender MCP.",
    cadrages: {
      front: [101, 38, 825, 1229],
      side: [117, 38, 605, 1229],
      back: [74, 38, 825, 1229],
      hero: [57, 89, 1164, 1645],
    },
  },
  {
    modele: "Claude Opus 5.6",
    effort: "xhigh",
    dossier: "orc_blademaster_opus/renders",
    blend: "orc_blademaster_opus/Maitre_des_Lames.blend",
    animations: {
      dossier: "orc_blademaster_opus_anim/previews",
      blend: "orc_blademaster_opus_anim/Maitre_des_Lames_anim.blend",
      etat: "terminé",
      effort: "xhigh", dureeSecondes: 3946, tokensEntree: 21634115, tokensCacheLus: 20944341, tokensSortie: 246787, coutUSD: 14.64,
      note: "la durée ne compte pas l’attente des réponses. Le résumé automatique du contexte n’est pas mesuré. Coût estimé au tarif public de l’API.",
    },
    dureeSecondes: 2540.452,
    tokensEntree: 9727961,
    tokensCacheLus: 9415324,
    tokensSortie: 187870,
    coutUSD: 8.14,
    triangles: 470794,
    note: "la durée, les tokens et le coût incluent l’installation de Blender MCP, mais pas le résumé automatique du contexte, non mesuré. Coût estimé au tarif public de l’API.",
    cadrages: {
      front: [156, 73, 1088, 1646],
      side: [201, 73, 1156, 1646],
      back: [143, 73, 1088, 1646],
      hero: [110, 234, 995, 1463],
    },
  },
];
