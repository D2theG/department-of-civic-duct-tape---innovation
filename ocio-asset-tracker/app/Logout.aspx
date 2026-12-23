<%@ Page Language="C#" AutoEventWireup="true" %>
<script runat="server">
  protected void Page_Load(object sender, EventArgs e)
  {
      System.Web.Security.FormsAuthentication.SignOut();
      Response.Cookies.Add(new HttpCookie(CurrentUser.RoleCookie, "") { Expires = DateTime.UtcNow.AddDays(-1) });
      Response.Redirect("~/Login.aspx");
  }
</script>
