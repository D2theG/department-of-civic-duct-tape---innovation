using System;
using System.Configuration;
using System.Web.UI;

public partial class SiteMaster : MasterPage
{
    protected void Page_Load(object sender, EventArgs e)
    {
        bool signedIn = Context.User != null && Context.User.Identity.IsAuthenticated;
        nav.Visible = signedIn;
        adminLink.Visible = CurrentUser.IsAdmin;
        who.Text = Db.H(CurrentUser.Name) + " (" + Db.H(CurrentUser.Role) + ")";
        build.Text = "build " + Db.H(ConfigurationManager.AppSettings["BuildRef"]) + " &middot; posture " +
                     Db.H(ConfigurationManager.AppSettings["Posture"]);
    }
}
