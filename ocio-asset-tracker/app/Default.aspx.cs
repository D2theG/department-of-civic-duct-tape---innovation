using System;
using System.Web.UI;

public partial class DashboardPage : Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        total.Text = Db.Scalar("SELECT COUNT(*) FROM dbo.Assets").ToString();
        inUse.Text = Db.Scalar("SELECT COUNT(*) FROM dbo.Assets WHERE Status = 'In Use'").ToString();
        stock.Text = Db.Scalar("SELECT COUNT(*) FROM dbo.Assets WHERE Status = 'In Stock'").ToString();
        lost.Text = Db.Scalar("SELECT COUNT(*) FROM dbo.Assets WHERE Status IN ('Lost','In Repair')").ToString();
        expiring.Text = Db.Scalar("SELECT COUNT(*) FROM dbo.SoftwareLicenses WHERE ExpiresOn BETWEEN CAST(GETDATE() AS date) AND DATEADD(day, 90, GETDATE())").ToString();
        byCategory.DataSource = Db.Query("SELECT Category, COUNT(*) AS Assets, SUM(CASE WHEN Status='In Use' THEN 1 ELSE 0 END) AS [In use], FORMAT(SUM(PurchaseCost),'C','en-US') AS [Purchase cost] FROM dbo.Assets GROUP BY Category ORDER BY COUNT(*) DESC");
        byCategory.DataBind();
        recentNotes.DataSource = Db.Query("SELECT TOP 8 a.AssetId, a.AssetTag, n.Author, n.CreatedOn FROM dbo.AssetNotes n JOIN dbo.Assets a ON a.AssetId = n.AssetId ORDER BY n.CreatedOn DESC");
        recentNotes.DataBind();
    }
}
