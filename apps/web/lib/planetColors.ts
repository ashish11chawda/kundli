/** One stable colour per graha, used in the chart, tables and timeline alike.
 *
 * Consistency is the point: once someone learns that the pink dot is Venus, that
 * holds everywhere in the app. Values live in globals.css so both themes can
 * adjust them for contrast.
 */
export const PLANET_COLOR: Record<string, string> = {
  Sun: "var(--p-sun)",
  Moon: "var(--p-moon)",
  Mars: "var(--p-mars)",
  Mercury: "var(--p-mercury)",
  Jupiter: "var(--p-jupiter)",
  Venus: "var(--p-venus)",
  Saturn: "var(--p-saturn)",
  Rahu: "var(--p-rahu)",
  Ketu: "var(--p-ketu)",
};
