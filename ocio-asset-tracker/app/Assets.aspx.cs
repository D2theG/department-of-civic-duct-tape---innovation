using System;
using System.Data;
using System.Web.UI;

public partial class AssetsPage : Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        if (!IsPostBack)
        {
            q.Text = Request.QueryString["q"] ?? "";
            category.SelectedValue = Request.QueryString["category"] ?? "";
            Bind(q.Text, category.SelectedValue);
        }
    }

    protected void Search_Click(object sender, EventArgs e)
    {
        Response.Redirect("~/Assets.aspx?q=" + Server.UrlEncode(q.Text) + "&category=" + Server.UrlEncode(category.SelectedValue));
    }

    void Bind(string term, string cat)
    {
        // Search box text is concatenated into the query (UNION-able).
        string sql =
            "SELECT TOP 200 a.AssetId, a.AssetTag, a.Category, a.Manufacturer + ' ' + a.Model AS Model, a.SerialNumber, a.Status, " +
            "ISNULL(e.FirstName + ' ' + e.LastName, '') AS AssignedTo, a.Location " +
            "FROM dbo.Assets a " +
            "LEFT JOIN dbo.Assignments s ON s.AssetId = a.AssetId AND s.ReturnedOn IS NULL " +
            "LEFT JOIN dbo.Employees e ON e.EmployeeId = s.EmployeeId " +
            "WHERE (a.AssetTag LIKE '%" + term + "%' OR a.SerialNumber LIKE '%" + term + "%' OR a.Model LIKE '%" + term +
            "%' OR a.Hostname LIKE '%" + term + "%' OR e.LastName LIKE '%" + term + "%')";
        if (cat != "") sql += " AND a.Category = '" + cat + "'";
        sql += " ORDER BY a.AssetTag";
        try
        {
            DataTable t = Db.Query(sql);
            results.DataSource = t;
            results.DataBind();
            summary.Text = t.Rows.Count + " asset(s)";
        }
        catch (Exception ex)
        {
            error.Text = "Search failed: " + Db.H(ex.Message);
            error.Visible = true;
        }
    }
}
