<script setup lang="ts">
const rows = [
  { app: 'ChatGPT / OpenAI', vendorClaim: '部分节点支持（视节点而定）', screenshot0819: '观察到部分 SG/JP/US 节点显示解锁，香港专线多为 仅APP(HK)', status: 'user_supplied / 待核验', limit: 'OpenAI 账号地区与风控独立生效' },
  { app: 'Gemini', vendorClaim: '部分节点支持（视节点而定）', screenshot0819: '08-19 62节点图中新加坡与部分地区显示解锁，日本/香港/美国部分行显示失败', status: 'user_supplied / 待核验', limit: '不支持节点级永久解锁保证' },
  { app: 'Claude', vendorClaim: '品牌资料记载支持', screenshot0819: '未在 08-19 截图中包含专项检测列', status: 'vendor_reported / not_tested', limit: 'Anthropic 对地区与账号合规要求严格' },
  { app: 'Netflix', vendorClaim: '品牌资料记载支持', screenshot0819: '08-19 62节点图多数节点显示解锁对应地区；2026-08-11 测速图未测流媒体', status: 'user_supplied / 待核验', limit: '自制剧与非自制剧规则不同' },
  { app: 'Disney+', vendorClaim: '品牌资料记载支持', screenshot0819: '08-19 62节点图香港/日本/新加坡多显示解锁，台湾节点多显示失败', status: 'user_supplied / 待核验', limit: '受地区版权政策动态变动影响' },
  { app: 'YouTube', vendorClaim: '品牌资料记载支持', screenshot0819: '08-19 62节点图多数节点显示解锁对应地区', status: 'user_supplied / 待核验', limit: '网页可达不等于免广告或特定地区内容' },
]
</script>

<template>
  <div class="jd-lab-box">
    <span class="jd-badge jd-badge-accent">图表 02 · AI 与流媒体可用性矩阵（来源严格分离）</span>
    <h3 style="color: #F1F5F9; margin: 8px 0 6px;">光速云 AI 与流媒体资料对照（区分品牌宣称与 2026-08-19 截图观察）</h3>
    <p style="font-size: 0.84rem; color: #B3C0D1; margin: 0 0 12px;">
      注意：2026-08-11 测速图仅测延迟与吞吐，不包含解锁列；下表解锁观察来自 2026-08-19 文件夹前 3 张 62 节点 SS 截图（图面未印品牌名，按待核验记录引用），不能推断长期或全部套餐可用。
    </p>
    <div class="jd-scroll-x">
      <table>
        <thead>
          <tr>
            <th>目标应用</th>
            <th>品牌资料声明</th>
            <th>08-19 62节点截图观察</th>
            <th>来源与状态</th>
            <th>限制条件</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in rows" :key="r.app">
            <td><strong>{{ r.app }}</strong></td>
            <td>{{ r.vendorClaim }}</td>
            <td>{{ r.screenshot0819 }}</td>
            <td>{{ r.status }}</td>
            <td>{{ r.limit }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="jd-watermark">机场端 JichangD · jichangd.homes</div>
  </div>
</template>
