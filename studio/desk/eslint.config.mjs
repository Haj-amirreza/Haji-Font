export default [
  {
    files: ["**/*.js"],
    rules: {
      "no-redeclare": "error",
      "no-dupe-keys": "error",
      "no-unreachable": "error",
      "no-constant-condition": "error",
      "no-cond-assign": "error",
      "no-fallthrough": "error",
      "no-unsafe-finally": "error",
      "no-self-assign": "error",
      "no-dupe-args": "error",
      "valid-typeof": "error",
      "no-unexpected-multiline": "error",
      "no-undef": "error",
    },
    languageOptions: {
      globals: Object.fromEntries(
        "console document location localStorage window navigator FontFace Blob URL TextEncoder IntersectionObserver ResizeObserver clearTimeout setTimeout matchMedia crypto CSS Option getComputedStyle atob Event performance module require DeskModel DeskWidgets DeskCharts library setupTri DeskDesign PenStudio Inspiration Picture Motion InkTheme Orbit FontGuide Chords Hand handTables HandFont penBytes cancelAnimationFrame requestAnimationFrame"
          .split(" ")
          .map((s) => [s, "readonly"]),
      ),
    },
  },
]
