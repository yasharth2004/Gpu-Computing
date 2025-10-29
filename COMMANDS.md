# Common Commands Reference

Quick reference for common tasks with this project.

## 🚀 Getting Started

### First Time Setup
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
./setup.sh
```

### Start Development Server
```bash
npm run dev
```
- Opens at: http://localhost:3000
- Hot reload enabled
- Press `Ctrl+C` to stop

## 🔧 Development Commands

### Install Dependencies
```bash
npm install
```

### Build for Production
```bash
npm run build
```
Output in `dist/` folder

### Preview Production Build
```bash
npm run preview
```
Test production build locally

### Check Code Quality
```bash
npm run lint
```
Find potential issues

### Fix Linting Issues
```bash
npm run lint -- --fix
```

## 📦 Package Management

### Add New Dependency
```bash
npm install package-name
```

### Add Dev Dependency
```bash
npm install -D package-name
```

### Update Dependencies
```bash
npm update
```

### Check Outdated Packages
```bash
npm outdated
```

## 🐛 Debugging

### Check Node Version
```bash
node --version
```
Should be 18+ or higher

### Check npm Version
```bash
npm --version
```

### Clear npm Cache
```bash
npm cache clean --force
```

### Reinstall Dependencies
```bash
rm -rf node_modules package-lock.json
npm install
```

### Check Port Usage
```bash
lsof -i :3000
```

### Kill Process on Port 3000
```bash
lsof -ti:3000 | xargs kill -9
```

## 🔍 Project Info

### View Dependency Tree
```bash
npm ls
```

### View Specific Package
```bash
npm ls package-name
```

### Project Statistics
```bash
npm run build
ls -lh dist/
```

## 🌐 Browser Commands

### Open in Browser
```bash
open http://localhost:3000
```

### Open with Specific Browser
```bash
# Chrome
open -a "Google Chrome" http://localhost:3000

# Firefox
open -a "Firefox" http://localhost:3000

# Safari
open -a "Safari" http://localhost:3000
```

## 📁 File Management

### View Project Structure
```bash
tree -L 2 -I 'node_modules|dist'
```

### Count Lines of Code
```bash
find src -name '*.tsx' -o -name '*.ts' | xargs wc -l
```

### Find Large Files
```bash
du -sh * | sort -hr | head -10
```

## 🔄 Git Commands (if using Git)

### Initialize Repository
```bash
git init
git add .
git commit -m "Initial commit: GPU/CPU Scheduler Visualizer"
```

### Check Status
```bash
git status
```

### View Changes
```bash
git diff
```

### Commit Changes
```bash
git add .
git commit -m "Your commit message"
```

## 🧹 Cleanup Commands

### Remove Build Folder
```bash
rm -rf dist
```

### Remove Node Modules
```bash
rm -rf node_modules
```

### Full Cleanup
```bash
rm -rf node_modules dist package-lock.json
npm install
```

## 📊 Performance Testing

### Measure Build Time
```bash
time npm run build
```

### Measure Bundle Size
```bash
npm run build
du -sh dist/
```

### Analyze Bundle
```bash
npm install -D rollup-plugin-visualizer
# Add to vite.config.ts and rebuild
```

## 🔧 Vite Specific

### Clear Vite Cache
```bash
rm -rf node_modules/.vite
```

### Vite Dev Server Options
```bash
npm run dev -- --port 3001  # Different port
npm run dev -- --host       # Expose to network
npm run dev -- --open       # Auto-open browser
```

## 🎨 Tailwind Specific

### Rebuild CSS
```bash
npx tailwindcss -i ./src/index.css -o ./dist/output.css
```

### Watch Mode
```bash
npx tailwindcss -i ./src/index.css -o ./dist/output.css --watch
```

## 📝 TypeScript Commands

### Type Check Only
```bash
npx tsc --noEmit
```

### Watch Type Errors
```bash
npx tsc --noEmit --watch
```

## 🚨 Emergency Fixes

### Can't Start Server
```bash
# 1. Kill existing process
lsof -ti:3000 | xargs kill -9

# 2. Clear cache
rm -rf node_modules/.vite

# 3. Reinstall
rm -rf node_modules package-lock.json
npm install

# 4. Try again
npm run dev
```

### Build Fails
```bash
# 1. Check TypeScript errors
npx tsc --noEmit

# 2. Clean build
rm -rf dist

# 3. Rebuild
npm run build
```

### Dependencies Issues
```bash
# Nuclear option - fresh install
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

## 🎓 Learning Commands

### View Component Structure
```bash
cat src/App.tsx
```

### View Scheduler Implementation
```bash
cat src/schedulers/cpuSchedulers.ts
cat src/schedulers/gpuSchedulers.ts
```

### Search for Specific Code
```bash
grep -r "function" src/
grep -r "interface" src/types/
```

## 📦 Export Project

### Create Archive
```bash
tar -czf gpu-scheduler.tar.gz \
  --exclude='node_modules' \
  --exclude='dist' \
  --exclude='.DS_Store' \
  .
```

### Unpack Archive
```bash
tar -xzf gpu-scheduler.tar.gz
cd gpu-scheduler
npm install
```

## 🔗 Quick Links

- Development: http://localhost:3000
- Documentation: README.md
- Quick Start: QUICKSTART.md
- Project Overview: PROJECT_OVERVIEW.md

## 💡 Pro Tips

1. **Keep Terminal Open**: Watch for errors in real-time
2. **Browser Console**: Press F12 to see JavaScript errors
3. **Hot Reload**: Save files to see changes instantly
4. **Component Inspector**: Use React DevTools extension
5. **Network Tab**: Monitor API calls and loading times

## 🆘 Get Help

```bash
# npm help
npm help
npm help <command>

# Vite help
npx vite --help

# TypeScript help
npx tsc --help
```

## 📞 Support

If commands don't work:
1. Check you're in the project directory
2. Verify Node.js is installed: `node --version`
3. Check npm is available: `npm --version`
4. Try running setup.sh again
5. Read error messages carefully

---

**Bookmark this file for quick reference!**
