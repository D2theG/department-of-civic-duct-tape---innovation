using System;
using System.Web.UI;

public partial class AdminUsersPage : Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        // Authorization trusts the AT_Role cookie, which the browser controls.
        if (!CurrentUser.IsAdmin)
        {
            denied.Visible = true;
            body.Visible = false;
            return;
        }
        grid.DataSource = Db.Query(
            "SELECT u.UserId, u.Username, u.PasswordHash, u.Role, ISNULL(e.FirstName + ' ' + e.LastName, '(service account)') AS Employee " +
            "FROM dbo.AppUsers u LEFT JOIN dbo.Employees e ON e.EmployeeId = u.EmployeeId ORDER BY u.UserId");
        grid.DataBind();
    }
}
