// The one config for the city page. Swap the render, links and copy here; nothing else hard-codes them.
window.CITY_CONFIG = {
  // Newest overview render (s7 build, 7 coral pins). To swap: drop the new 2400x1350 render in img/ and change src.
  image: { src: 'img/overview.webp?v=2', w: 2400, h: 1350 },
  // city.py cams['overview']: ortho, az -45, el 35, ortho width 168 m, target (-27, 47, 0) -> 14.2857 px/m at 2400 px
  camera: { target: [-27, 47, 0], orthoWidth: 168, elevation: 35 },
  pinZ: 10.7,                 // pin centre height (m) above the plot, measured from the render's pin boxes
  portfolio: 'https://abhishek-portfolio-ui-ux.vercel.app/',
  owner: 'Abhishek',
  welcomeTarget: 'my-work',   // "See my work" goes here
  heroStart: [4, 14],         // Studio Square, where the hero waits
  walkSpeed: 4.5,             // m/s (game speed, not real walking)
  rideSpeed: 12,              // m/s on the scooter
  rideAfter: 40,              // trips longer than this (m) go by scooter
  seaY: 75.5,                 // north of this is sea (layout_plan BEACH_Y 70 .. SEA_Y 76)
  pier: [-83.5, 70, -80.5, 100],
  pierEnd: [-82, 98.5],
  // Route order from layout_plan.py STOPS. pinPx = pin box centre in the render's JSON (b_overview.png.json); built:false = not in the render yet.
  // link: placeholder routes on the live portfolio (hash router: #/studio, #/case-study-NN). Replace when each page is final.
  places: [
    { id: 'home', name: 'Home', kind: 'Who I am', xy: [-20, -29.55], built: false },
    { id: 'starbucks', name: 'Starbucks', kind: 'Coffee stop', xy: [20, -29.55], built: true, pinPx: [913.4, 1304.5], door: [8, -24],   // plot sits on the image's bottom edge: door point moved on-screen
      story: 'Every good brief starts with a cold coffee and a notebook.', link: null },
    { id: 'my-studio', name: 'My Studio', kind: 'Where I make things', xy: [0, 29.2], built: true, pinPx: [1301.5, 809.7],
      story: 'The room where ideas get sketched, broken and built again.', link: '#/studio', linkLabel: 'Visit the studio' },
    { id: 'nike', name: 'Nike', kind: 'Brand stop', xy: [-27, 11.7], built: true, pinPx: [861.8, 742.7],
      story: 'Where I pick up running shoes and keep forgetting to use them.', link: null },
    { id: 'my-work', name: 'My Work', kind: 'Case studies', xy: [-58, 11.7], built: true, pinPx: [544.4, 567.1],
      story: 'The products I have designed and shipped, from first sketch to launch.', link: '#/case-study-19', linkLabel: 'View case study' },
    { id: 'how-i-work', name: 'How I Work', kind: 'My process', xy: [-88, 11.7], built: false },
    { id: 'arcade', name: 'Arcade', kind: 'Play', xy: [-82, 56.45], built: false },
    { id: 'mimis-poha', name: "Mimi's Poha", kind: 'Food stall', xy: [-48, 56.45], built: false },
    { id: 'mcdonalds', name: "McDonald's", kind: 'Food stop', xy: [-12, 56.45], built: true, pinPx: [1457.7, 584.3],
      story: 'Late-night fries after a long design review.', link: null },
    { id: 'minh-hien', name: "Minh Hien's House", kind: 'Someone special', xy: [-24, 56.45], built: true, island: true,   // d31: island-only place (the island page reads it from island.json)
      story: 'Someone very special to me stays here.', link: null },
    { id: 'travel', name: 'Travel', kind: 'Places I have been', xy: [24, 56.45], built: true, pinPx: [1824.8, 779.4],
      story: 'Trips, streets and cities that quietly shape how I design.', link: null },
    { id: 'say-hello', name: 'Say Hello', kind: 'Contact', xy: [60, 56.45], built: true, pinPx: [2190.4, 999.7],
      story: 'Got a product that needs a designer? Drop me a line.', link: '#/studio', linkLabel: 'Say hello' },
  ],
  dog: { xy: [-7, 9.5] },
  birds: [
    { kind: 'koel', xy: [9, 19] },
    { kind: 'myna', xy: [11, 17.5] },
    { kind: 'myna', xy: [27, 24] },
    { kind: 'crow', xy: [-46, 4.5] },
    { kind: 'crow', xy: [32, 61] },
    { kind: 'koel', xy: [-20, 62] },
  ],
  tasks: [
    { id: 'ride', label: 'Ride the scooter' },
    { id: 'dog', label: 'Pet the street dog' },
    { id: 'birds', label: 'Send the birds flying' },
    { id: 'koel', label: 'Hear the koel (sound on)' },
    { id: 'pier', label: 'Walk to the end of the pier' },
  ],
};
