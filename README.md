# 给妈妈的一封生日信

一个不需要构建的静态生日网站：拆开信封、读信、翻花笺、吹蜡烛许愿，再收下四张长期有效的陪伴券。手机和电脑都已适配，推送代码即可由 GitHub Pages 自动发布。

**在线访问：** <https://plutonebula.github.io/happy-birthday-mom/>

把链接发到微信或短信，妈妈用手机点开就能看。微信里如果没有弹出系统分享面板，“把这份心意分享给家人”按钮会改为复制链接；也可以点微信右上角的“···”直接发给家人。

![生日信分享卡片](./assets/images/share-card.png)

> 站内目前的文案和插画是温暖、通用的模板，没有写入任何关于某位妈妈的真实经历。换成你自己的名字、称呼和真实故事，这份礼物会更专属。

## 里面有什么

- **一封可以拆开的信**：打开时信封翻盖、火漆印淡出，信纸抽出，同时出现花瓣和音乐盒。
- **首屏与手写长信**：原创花瓶插画、手写体称呼、可以慢慢读的生日信。
- **时光相册**：四张原创生活插画；手机上左右滑动，电脑上四张错落摆放。可以换成真实照片。
- **四张花笺**：健康、欢喜、自在、被爱。轻点翻开，再点合上。
- **许愿蛋糕**：五支蜡烛可以逐支吹灭，也可以一键吹灭；全部熄灭后出现许愿寄语和花瓣，还能重新点亮。
- **四张陪伴券**：点一下盖上“收下啦”印章，像一张可以兑现的承诺。
- **音乐盒**：原创八音盒小曲，右上角随时暂停/继续；也可以从开场“安静地打开”，不播放音乐。
- **细节照顾**：手机安全区、触摸反馈、键盘操作、读屏标签、`prefers-reduced-motion` 减弱动态效果；没有统计脚本、外部 CDN、Cookie 或追踪请求。
- **零运行时依赖**：纯 HTML / CSS / JavaScript，字体、音频、插画都在仓库内；不需要 npm 构建。

## 本地预览

仓库不需要安装依赖就能运行。推荐用任何静态服务器打开，例如：

```powershell
python -m http.server 58238 --bind 127.0.0.1
# 或 npm run preview（同样依赖本机的 python 命令）
```

然后访问 <http://127.0.0.1:58238/>。建议不要直接双击 `index.html`：`file://` 下部分浏览器会限制字体或音频加载。

## 改成妈妈专属的版本

主要文案集中在 [`assets/js/config.js`](assets/js/config.js)，保存后刷新页面即可，不用重新构建。

| 想改什么 | 改哪里 |
| --- | --- |
| 称呼、落款 | `site.momName`、`site.sender`；文案里的 `{momName}`、`{sender}` 会自动替换 |
| 浏览器标题和分享简介 | `site.title`、`site.description` |
| 开场、首屏、信的标题和正文 | `intro`、`hero`、`letter` 下的字段 |
| 信的段落 | `letter.paragraphs` 数组；`letter.title` 等字段里的 `\n` 表示手动换行 |
| 相册照片和说明 | `memories.items` |
| 花笺祝福 | `wishes.items`（`tone` 可选 `rose`、`gold`、`sage`、`wine`） |
| 许愿后的寄语 | `cake.messageTitle`、`cake.message` |
| 陪伴券 | `promises.items`；标题里写 `\n` 可手动换行 |
| 结尾文案、分享文字 | `closing`、`footer` |
| 音乐盒 | 保持文件名不变，替换 [`birthday-music-box.mp3`](assets/audio/birthday-music-box.mp3)；或改 [`assets/js/main.js`](assets/js/main.js) 里的音频路径 |

### 换成真实照片

把照片放进 `assets/images/`（文件名建议用英文和数字），再改 `memories.items`，例如：

```js
{
  src: "assets/images/photo-01.jpg",
  alt: "妈妈和我在海边看日落",
  caption: "一起看海",
  note: "那天风很大，你笑得比阳光还亮。",
},
```

建议竖版 **4:5**、宽度 800–1200 像素、单张压缩到 400 KB 以内；四张在电脑上的构图最完整，多于四张会自动换行。`alt` 请写一句照片描述，方便读屏软件朗读。

### 名字、域名和分享卡片

页面 `<head>` 里的 `canonical`、`og:url`、`og:image`、`twitter:image` 目前指向这个已部署的网址。如果你把仓库改名、换账号或绑定自己的域名，请把 [`index.html`](index.html) 里的这些绝对网址一起替换。`og:title` 等静态字段也建议同步修改（页面运行后 JavaScript 会更新标题和简介，但社交平台抓取时不会执行 JavaScript）。

想调整配色或字体大小，可以改 [`assets/css/style.css`](assets/css/style.css) 顶部的 CSS 变量；插画、音乐和字体子集也保留了生成脚本：

- [`tools/draw_art.py`](tools/draw_art.py)：重新生成原创 SVG 插画
- [`tools/generate_music.py`](tools/generate_music.py)：重新合成音乐盒小曲（需要 NumPy 和 ffmpeg）
- [`tools/subset_fonts.py`](tools/subset_fonts.py)：按页面现有文字重新裁剪 WOFF2 字体（需要 `fonttools`）。只改称呼等少量文字时一般不用执行，缺字会自动回退到系统的宋体/楷体。
- [`tools/share-card.html`](tools/share-card.html)：分享卡片的源文件，可用浏览器截图为 1200×630 的 [`share-card.png`](assets/images/share-card.png)

## GitHub Pages 自动部署

当前仓库已经启用 GitHub Pages，工作流在 [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml)：

1. 推送到 `main` 分支（或手动触发 `workflow_dispatch`）。
2. `build` 任务只把 `index.html`、`robots.txt` 和 `assets/` 复制到 `_site`，检查关键文件是否存在，再上传 Pages artifact。
3. `deploy` 任务通过官方 `actions/deploy-pages` 发布。
4. 通常 1–2 分钟后更新；之后每次改完文案推送，都会自动重新发布。

Actions 固定在支持 Node 24 的当前版本，并按提交 SHA 固定：`checkout v7.0.1`、`configure-pages v6.0.0`、`upload-pages-artifact v5.0.1`、`deploy-pages v5.0.1`。

如果要在另一个账号或仓库名上从零部署：

```powershell
gh repo create happy-birthday-mom --public
git remote add origin https://github.com/<你的用户名>/happy-birthday-mom.git
gh api --method POST repos/<你的用户名>/happy-birthday-mom/pages -f build_type=workflow
git push -u origin main
```

也可以在网页端操作：创建公开仓库并推送 `main`，到 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，再在 **Actions** 里运行或等待 `Deploy birthday site to GitHub Pages`。如果 Pages 尚未开启，工作流可能在 Configure Pages 一步失败，先在 Settings 里把 Source 设为 GitHub Actions 即可。

> **大陆网络提示**：`github.io` 在部分地区的运营商网络下可能加载较慢，甚至打不开。如果妈妈手机打不开，可以先换 Wi‑Fi 或流量重试；更稳妥的办法是绑定自己的域名（Settings → Pages → Custom domain），或把同一份 `index.html` + `assets/` 原样部署到 Cloudflare Pages、Vercel 等静态托管，代码不用改。绑定新域名后记得同步上面提到的绝对网址。

## 自动化检查

可选的界面测试用 Playwright 驱动本机 Chrome 或 Edge，不会参与网站部署：

```powershell
npm install
npm run preview          # 终端 A：启动本地服务器（http://127.0.0.1:58238/）
npm run test:ui          # 终端 B：桌面、平板、手机与减弱动态效果检查
```

可以用 `BASE_URL` 指定别的本地地址，用 `CHROME_PATH` 指定浏览器路径。测试会覆盖：开场键盘焦点与滚动锁、音乐开关、花笺翻转、逐支吹蜡烛与重置、陪伴券盖章、分享复制、回放信封、手机相册横滑、手机端触控、页面横向溢出、控制台/资源错误，以及减弱动态效果模式。截图和结果保存在 `tools/preview/`（不提交）。

另外做过的人工/工具检查：

- 在 **320、360、375、390、430、600、768、1024、1280、1440、1920 px** 宽度下检查过页面，没有文档级横向溢出；开场页在 320×568 也能完整显示主按钮。
- 用 axe-core 对开场和展开后的桌面、手机页面做过 WCAG A/AA 自动扫描，未发现违规项；自动扫描不能代替完整的人工无障碍测试。

## 素材与隐私

- 插画、图标、分享图、音乐均由本仓库脚本原创生成；未使用第三方图片或音乐。
- 字体为本地子集：[Noto Serif SC](./assets/fonts/licenses/NotoSerifSC-OFL.txt)、[Cormorant Garamond](./assets/fonts/licenses/CormorantGaramond-OFL.txt)、[Ma Shan Zheng](./assets/fonts/licenses/MaShanZheng-OFL.txt)，均按 SIL Open Font License 1.1 使用，许可文件在 [`assets/fonts/licenses/`](./assets/fonts/licenses/)。
- 页面没有外部请求、分析或追踪。仓库是公开的，**上传真实照片、姓名或日期前请记得：任何拿到链接的人都能查看和下载这些文件**。页面也设置了 `noindex` 和 [`robots.txt`](./robots.txt)，避免被搜索引擎收录，但这不等于访问控制。
