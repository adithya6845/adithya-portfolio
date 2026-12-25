import { defineConfig } from "vite";
import { existsSync } from "node:fs";
import { resolve } from "node:path";

const root = process.cwd();

// Static hosts resolve /projects/lumora to projects/lumora/index.html.
// Vite's dev and preview servers do not, so rewrite clean URLs here.
function cleanUrls() {
  const rewrite = (req, _res, next) => {
    if (req.url) {
      const [pathname, query] = req.url.split("?");
      if (
        pathname !== "/" &&
        !pathname.endsWith("/") &&
        !/\.[a-zA-Z0-9]+$/.test(pathname) &&
        existsSync(resolve(root, `.${pathname}`, "index.html"))
      ) {
        req.url = `${pathname}/index.html${query ? `?${query}` : ""}`;
      }
    }
    next();
  };

  return {
    name: "clean-urls",
    configureServer(server) {
      server.middlewares.use(rewrite);
    },
    configurePreviewServer(server) {
      server.middlewares.use(rewrite);
    },
  };
}

export default defineConfig({
  appType: "mpa",
  plugins: [cleanUrls()],
  server: {
    host: "0.0.0.0",
    port: 3000,
    strictPort: true,
  },
  preview: {
    host: "0.0.0.0",
    port: 3000,
    strictPort: true,
  },
  build: {
    target: "es2020",
    cssCodeSplit: false,
    rollupOptions: {
      input: {
        home: resolve(root, "index.html"),
        lumora: resolve(root, "projects/lumora/index.html"),
        sentinalSre: resolve(root, "projects/sentinal-sre/index.html"),
        orchestrix: resolve(root, "projects/orchestrix/index.html"),
        visionTransformer: resolve(root, "projects/vision-transformer/index.html"),
      },
    },
  },
});
