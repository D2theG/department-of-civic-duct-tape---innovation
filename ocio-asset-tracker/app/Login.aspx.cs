using System;
using System.Data;
using System.Web;
using System.Web.Security;
using System.Web.UI;

public partial class LoginPage : Page
{
    protected void SignIn_Click(object sender, EventArgs e)
    {
        // Legacy login: the username goes straight into the SQL text.
        string sql = "SELECT TOP 1 Username, Role FROM dbo.AppUsers WHERE Username = '" + username.Text +
                     "' AND PasswordHash = '" + Db.Md5(password.Text) + "'";
        DataTable t;
        try
        {
            t = Db.Query(sql);
        }
        catch (Exception ex)
        {
            // "Helpful" error for the service desk: shows the database error.
            error.Text = "Login failed: " + Db.H(ex.Message);
            error.Visible = true;
            return;
        }
        if (t.Rows.Count == 0)
        {
            error.Text = "Unknown username or password.";
            error.Visible = true;
            return;
        }
        string user = t.Rows[0]["Username"].ToString();
        Response.Cookies.Add(new HttpCookie(CurrentUser.RoleCookie, t.Rows[0]["Role"].ToString()));
        FormsAuthentication.RedirectFromLoginPage(user, false);
    }
}
