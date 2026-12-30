import { execFileSync } from "node:child_process";
import { readFile, stat } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const root = fileURLToPath(new URL("../../../", import.meta.url));
const failures = [];
const required = new Set([
  "settings.gradle.kts", "composeApp/build.gradle.kts",
  "composeApp/src/commonMain/kotlin/org/skyos/app/App.kt",
  "composeApp/src/androidMain/AndroidManifest.xml",
  "composeApp/src/androidMain/kotlin/org/skyos/app/GemmaPanel.kt",
  "src/main.py", "src/model_client.py", "docs/README.md",
  "Agency-Level-Up/docs/README.md", "SkyOS-Chore/docs/README.md",
  "Sicherheitsrichtlinien/README.md",
]);

async function readJson(path) {
  return JSON.parse(await readFile(resolve(root, path), "utf8"));
}

try {
  const manifest = await readJson("skyos_manifest.json");
  if (!Array.isArray(manifest.platforms) || !manifest.platforms.length) {
    failures.push("No platforms listed in skyos_manifest.json");
  }
  for (const path of Object.values(manifest.components)) required.add(path);
  const registry = await readJson("Sicherheitsrichtlinien/modules_registry.json");
  if (!Array.isArray(registry.modules) || !registry.modules.length) {
    throw new Error("Missing module list");
  }
  for (const { path } of registry.modules) {
    if (!(await stat(resolve(root, path))).isDirectory()) failures.push(path + " is not a directory");
  }
} catch (error) {
  failures.push(error.message);
}

// Archives and Docker builds can lack Git metadata.
try {
  await stat(resolve(root, ".git"));
  const files = execFileSync("git", ["ls-files", "-z"], { cwd: root, encoding: "utf8" });
  for (const file of files.split("\0")) if (file) required.add(file);
} catch (error) {
  if (error.code !== "ENOENT" || error.path !== resolve(root, ".git")) failures.push(error.message);
}

for (const path of required) {
  try {
    const info = await stat(resolve(root, path));
    if (!info.isFile() || !info.size) failures.push("Empty or invalid file: " + path);
  } catch (error) {
    failures.push(error.message);
  }
}

if (failures.length) {
  console.error(failures.join("\n"));
  process.exitCode = 1;
} else {
  console.log("SkyOS structure checked: " + required.size + " files.");
}
