using System;
using System.Web.UI;

public partial class LicensesPage : Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        grid.DataSource = Db.Query(
            "SELECT l.Product, l.Vendor, '*****-' + RIGHT(l.LicenseKey, 5) AS [Key], l.Seats, l.SeatsUsed AS [Used], " +
            "CONVERT(char(10), l.ExpiresOn, 23) AS [Expires], l.CostCenter AS [Cost center], e.FirstName + ' ' + e.LastName AS [Owner] " +
            "FROM dbo.SoftwareLicenses l JOIN dbo.Employees e ON e.EmployeeId = l.OwnerEmployeeId ORDER BY l.ExpiresOn");
        grid.DataBind();
    }
}
