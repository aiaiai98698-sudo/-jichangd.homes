<script setup lang="ts">
defineProps<{
  title?: string
}>()
</script>

<template>
  <div class="jd-lab-box">
    <span class="jd-badge jd-badge-accent">图表 03 · 网络路径原理示意（Illustration）</span>
    <h3 style="color: #F1F5F9; margin: 8px 0 6px;">{{ title || '从设备端到目标服务的典型网络转发层级示意' }}</h3>
    <p style="font-size: 0.84rem; color: #B3C0D1; margin: 0 0 14px;">
      本图展示通用网络技术原理分层，不代表任何具体品牌的实际物理拓扑或专属城市中转节点。
    </p>
    <div class="jd-scroll-x">
      <svg viewBox="0 0 820 170" width="820" height="170" style="width: 100%; height: auto; display: block;" role="img" aria-label="网络路径技术原理示意图">
        <rect x="10" y="34" width="136" height="84" rx="12" fill="#172235" stroke="#54C6A0" stroke-width="1.8" />
        <text x="78" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#F1F5F9">终端设备</text>
        <text x="78" y="92" text-anchor="middle" font-size="11" fill="#B3C0D1">Win/Mac/手机/路由</text>

        <line x1="146" y1="76" x2="188" y2="76" stroke="#8CA9D6" stroke-width="2" />
        <rect x="188" y="34" width="142" height="84" rx="12" fill="#172235" stroke="#8CA9D6" stroke-width="1.8" />
        <text x="259" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#F1F5F9">客户端内核</text>
        <text x="259" y="92" text-anchor="middle" font-size="11" fill="#B3C0D1">Mihomo / sing-box</text>

        <line x1="330" y1="76" x2="372" y2="76" stroke="#8CA9D6" stroke-width="2" stroke-dasharray="5 4" />
        <rect x="372" y="34" width="142" height="84" rx="12" fill="#1E2B40" stroke="#E4B45D" stroke-width="1.8" />
        <text x="443" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#F1F5F9">接入与传输层</text>
        <text x="443" y="92" text-anchor="middle" font-size="11" fill="#E7B96B">直连 / 中转 / IEPL</text>

        <line x1="514" y1="76" x2="556" y2="76" stroke="#E4B45D" stroke-width="2" stroke-dasharray="5 4" />
        <rect x="556" y="34" width="122" height="84" rx="12" fill="#172235" stroke="#8CA9D6" stroke-width="1.8" />
        <text x="617" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#F1F5F9">落地出口</text>
        <text x="617" y="92" text-anchor="middle" font-size="11" fill="#B3C0D1">地区 IP / ASN 属性</text>

        <line x1="678" y1="76" x2="710" y2="76" stroke="#54C6A0" stroke-width="2" />
        <rect x="710" y="34" width="100" height="84" rx="12" fill="#172235" stroke="#54C6A0" stroke-width="1.8" />
        <text x="760" y="68" text-anchor="middle" font-size="14" font-weight="700" fill="#F1F5F9">目标应用</text>
        <text x="760" y="92" text-anchor="middle" font-size="11" fill="#B3C0D1">AI / 流媒体 / Web</text>

        <line x1="16" y1="146" x2="54" y2="146" stroke="#8CA9D6" stroke-width="2" />
        <text x="62" y="150" font-size="11" fill="#B3C0D1">本地接管（系统代理/TUN）</text>
        <line x1="250" y1="146" x2="290" y2="146" stroke="#E4B45D" stroke-width="2" stroke-dasharray="5 4" />
        <text x="298" y="150" font-size="11" fill="#B3C0D1">加密隧道（具体物理链路以实际证据为准，虚线表示待核实差异）</text>
      </svg>
    </div>
    <div class="jd-watermark">机场端 JichangD · jichangd.homes · 原理示意</div>
  </div>
</template>
