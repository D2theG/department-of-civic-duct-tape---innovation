<%@ Page Language="C#" AutoEventWireup="true" %>
<script runat="server">
  // Deploy smoke test: proves IIS, ASP.NET, the compiler and SQL all work.
  protected void Page_Load(object sender, EventArgs e)
  {
      Response.ContentType = "text/plain";
      try
      {
          Response.Write("ok assets=" + Db.Scalar("SELECT COUNT(*) FROM dbo.Assets"));
      }
      catch (Exception ex)
      {
          Response.StatusCode = 503;
          Response.Write("db error: " + ex.GetType().Name);
      }
  }
</script>
