// OMP copies marketplace plugins with fs.cp, which rewrites relative symlinks as absolute links
// into the install source (a marketplace clone or local checkout), so the installed plugin
// silently follows later changes there. Point those links back inside this installed plugin.
import { existsSync, readdirSync, readFileSync, readlinkSync, renameSync, symlinkSync } from "node:fs";
import { dirname, isAbsolute, join, relative } from "node:path";

function repair(root, marker, dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) repair(root, marker, path);
    if (!entry.isSymbolicLink()) continue;
    const target = readlinkSync(path);
    if (!isAbsolute(target)) continue;
    // The source plugin directory carries the plugin name; the rest of the target is the in-plugin path.
    for (let i = target.indexOf(marker); i !== -1; i = target.indexOf(marker, i + 1)) {
      const inside = join(root, target.slice(i + marker.length));
      if (!existsSync(inside)) continue;
      const tmp = `${path}.${process.pid}.tmp`;
      symlinkSync(relative(dirname(path), inside), tmp);
      renameSync(tmp, path);
      break;
    }
  }
}

export default function repairInstalledSymlinks() {
  const root = dirname(import.meta.dirname);
  const { name } = JSON.parse(readFileSync(join(root, ".claude-plugin", "plugin.json"), "utf8"));
  repair(root, `/${name}/`, root);
}
