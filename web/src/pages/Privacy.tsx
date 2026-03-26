export default function Privacy() {
  return (
    <div className="card stack">
      <h2>隐私政策（摘要草案）</h2>
      <p>
        <strong>存储内容：</strong>账号信息、会话与消息、课题与任务、上传文件及其提取摘录、文献检索与速递缓存、偏好设置与可选的游戏化数据。
      </p>
      <p>
        <strong>模型调用：</strong>对话内容会发送至你部署环境所配置的 OpenAI 兼容接口处理；请勿在对话中提交高度敏感个人信息。
      </p>
      <p>
        <strong>删除：</strong>你可删除会话与课题；删除账号与全量擦除流程应在正式产品中由运营方提供明确入口（当前 MVP 需联系管理员）。
      </p>
      <p>正式对外服务前将替换为经审阅的法律文本。</p>
    </div>
  );
}
