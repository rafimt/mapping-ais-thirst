// Circle size for a data centre. Uses only the published power (MW): circle AREA is proportional to MW.
// No water volume, utilisation, PUE or WUE is assumed anywhere in the app.
export const radiusForMw = (mw) => Math.max(4, 4.5 * Math.sqrt(mw));
export const NO_MW_RADIUS = 5;
