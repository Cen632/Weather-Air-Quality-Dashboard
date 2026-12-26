# 部署說明

## 網站網址

https://yellow-pond-0a46cfd10.8.azurestaticapps.net

## 部署流程

push 或合併到 `main` → GitHub Actions 自動執行 → 部署到 Azure Static Web Apps

## 設定

- 方案：Azure Static Web Apps（Free）
- Workflow：`.github/workflows/azure-static-web-apps-yellow-pond-0a46cfd10.yml`
- App location：`/`；Api location、Output location 留空

## 查看部署紀錄

GitHub repo → Actions 分頁 → Azure Static Web Apps CI/CD
