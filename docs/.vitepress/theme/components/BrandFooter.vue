<script setup lang="ts">
import { useSiteData } from '../composables/useSiteData'

const { siteConfig } = useSiteData()
</script>

<template>
  <footer class="jd-footer" role="contentinfo">
    <div class="jd-footer-inner">
      <div class="jd-footer-col jd-footer-brand">
        <div class="jd-footer-logo-row">
          <img src="/logo-dark.svg" alt="机场端 JichangD 标识" width="44" height="44" />
          <div>
            <div class="jd-footer-title">机场端 JichangD</div>
            <div class="jd-footer-concept">{{ siteConfig.concept }}</div>
          </div>
        </div>
        <p class="jd-footer-slogan">{{ siteConfig.slogan }}</p>
        <p class="jd-footer-desc">
          专注中文机场推荐、六大设备平台代理指南、28 款客户端兼容性核验、套餐价格数据库、网络连接诊断及真实数据研究。
        </p>
        <div class="jd-footer-badges">
          <span class="jd-dev-pill">开发阶段：indexable: false（本地预览）</span>
          <a href="https://t.me/XXFF555333" target="_blank" rel="noopener noreferrer" class="jd-tg-link">
            Telegram：@XXFF555333
          </a>
        </div>
      </div>

      <div class="jd-footer-col">
        <h3>核心知识与工具</h3>
        <ul class="jd-footer-links">
          <li><a href="/recommend/">机场推荐与排行榜</a></li>
          <li><a href="/brands/">34 家机场品牌全库</a></li>
          <li><a href="/brands/guangsuyun">光速云旗舰深评（主推）</a></li>
          <li><a href="/devices/">六大设备平台中心</a></li>
          <li><a href="/clients/">28 款客户端百科</a></li>
          <li><a href="/compatibility/">D-Compatibility 兼容查询</a></li>
          <li><a href="/plans/">套餐价格与成本计算</a></li>
          <li><a href="/diagnostics/">D-Diagnostics 连接诊断</a></li>
          <li><a href="/network/">线路、协议与测速百科</a></li>
          <li><a href="/ai/">AI 工具库（45 款）</a></li>
          <li><a href="/resources/">免费资源库（48 项）</a></li>
          <li><a href="/lab/">D-Lab 证据与数据实验室</a></li>
        </ul>
      </div>

      <div class="jd-footer-col">
        <h3>可信度与治理中心</h3>
        <ul class="jd-footer-links">
          <li><a href="/about/">关于机场端</a></li>
          <li><a href="/methodology/">研究与评测方法</a></li>
          <li><a href="/editorial-policy/">编辑原则与真实性准则</a></li>
          <li><a href="/evidence/">事实来源与测试证据库</a></li>
          <li><a href="/disclosure/">商业推广与利益披露</a></li>
          <li><a href="/intel/">消费风险与避坑情报</a></li>
          <li><a href="/privacy/">隐私政策（不收集订阅）</a></li>
          <li><a href="/terms/">使用条款</a></li>
          <li><a href="/contact/">联系方式与内容纠错</a></li>
          <li><a href="/changelog/">网站更新记录</a></li>
          <li><a href="/sitemap/">HTML 网站地图</a></li>
          <li><a href="/search/">Pagefind 全站搜索</a></li>
        </ul>
      </div>
    </div>

    <div class="jd-footer-bottom">
      <span>Copyright © 2026 机场端 JichangD · jichangd.homes</span>
      <span>本站含商业推广链接，与品牌资料、实测证据及客观计算严格分离。</span>
    </div>
  </footer>
</template>

<style scoped>
.jd-footer {
  background: var(--jd-lab-bg);
  color: var(--jd-lab-text);
  border-top: 1px solid var(--jd-lab-border);
  padding: 48px 24px 28px;
  margin-top: 56px;
}
.jd-footer-inner {
  max-width: 1320px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1.35fr 1fr 1fr;
  gap: 36px;
}
.jd-footer-logo-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.jd-footer-title {
  font-size: 1.15rem;
  font-weight: 700;
  color: #FFFFFF;
}
.jd-footer-concept {
  font-family: var(--vp-font-family-mono);
  font-size: 0.76rem;
  color: var(--jd-accent);
  letter-spacing: 0.06em;
}
.jd-footer-slogan {
  font-weight: 600;
  color: #E8F0ED;
  margin: 8px 0 6px;
}
.jd-footer-desc {
  font-size: 0.88rem;
  color: var(--jd-lab-muted);
  line-height: 1.6;
  margin: 0 0 14px;
}
.jd-footer-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.jd-dev-pill {
  font-size: 0.76rem;
  padding: 3px 10px;
  border-radius: 999px;
  background: rgba(228, 180, 93, 0.16);
  border: 1px solid rgba(228, 180, 93, 0.4);
  color: var(--jd-accent);
}
.jd-tg-link {
  font-size: 0.82rem;
  color: #54C6A0;
  text-decoration: none;
  font-weight: 600;
}
.jd-tg-link:hover {
  text-decoration: underline;
}
.jd-footer-col h3 {
  font-size: 0.96rem;
  font-weight: 700;
  color: #FFFFFF;
  margin: 0 0 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--jd-lab-border);
}
.jd-footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 14px;
}
.jd-footer-links a {
  color: var(--jd-lab-muted);
  text-decoration: none;
  font-size: 0.86rem;
  transition: color 140ms ease;
}
.jd-footer-links a:hover {
  color: var(--jd-accent);
}
.jd-footer-bottom {
  max-width: 1320px;
  margin: 32px auto 0;
  padding-top: 18px;
  border-top: 1px solid var(--jd-lab-border);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  font-size: 0.8rem;
  color: var(--jd-lab-muted);
}
@media (max-width: 960px) {
  .jd-footer-inner {
    grid-template-columns: 1fr;
    gap: 28px;
  }
}
@media (max-width: 520px) {
  .jd-footer-links {
    grid-template-columns: 1fr;
  }
}
</style>
