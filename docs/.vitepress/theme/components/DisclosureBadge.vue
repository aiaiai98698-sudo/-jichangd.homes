<script setup lang="ts">
defineProps<{
  text?: string
}>()
</script>

<template>
  <div class="jd-disclosure">
    <strong>商业与真实性披露：</strong>
    {{ text || '含推广链接，通过链接注册可能为本站带来佣金。商业推荐顺序不代表客观网络性能、安全性或稳定性排名；购买前请核对官网现行价格与服务条款。' }}
    <a href="/disclosure/" style="margin-left: 6px; color: var(--jd-primary); font-weight: 600;">查看完整披露规则</a>
  </div>
</template>
