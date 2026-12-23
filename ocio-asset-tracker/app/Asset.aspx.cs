using System;
using System.Data;
using System.Web.UI;

public partial class AssetPage : Page
{
    string Id { get { return Request.QueryString["id"] ?? "0"; } }

    protected void Page_Load(object sender, EventArgs e)
    {
        addNote.Visible = CurrentUser.CanEdit;
        Bind();
    }

    void Bind()
    {
        try
        {
            // The id comes from the query string unchecked; any asset can be opened.
            DataTable a = Db.Query("SELECT AssetTag AS [Asset tag], Category, Manufacturer, Model, SerialNumber AS [Serial number], " +
                                   "Hostname, Status, CONVERT(char(10), PurchaseDate, 23) AS [Purchased], FORMAT(PurchaseCost, 'C', 'en-US') AS [Cost], Location, Notes " +
                                   "FROM dbo.Assets WHERE AssetId = " + Id);
            if (a.Rows.Count == 0)
            {
                found.Visible = false;
                error.Text = "No such asset.";
                error.Visible = true;
                return;
            }
            tag.Text = Db.H(a.Rows[0][0]);
            details.DataSource = a;
            details.DataBind();
            history.DataSource = Db.Query(
                "SELECT e.FirstName + ' ' + e.LastName AS Employee, e.Email, e.Org + ISNULL('/' + e.SubOrg, '') AS [Org], " +
                "CONVERT(char(10), s.AssignedOn, 23) AS [Assigned], CONVERT(char(10), s.ReturnedOn, 23) AS [Returned], b.FirstName + ' ' + b.LastName AS [Issued by], s.Notes " +
                "FROM dbo.Assignments s JOIN dbo.Employees e ON e.EmployeeId = s.EmployeeId " +
                "JOIN dbo.Employees b ON b.EmployeeId = s.AssignedBy WHERE s.AssetId = " + Id + " ORDER BY s.AssignedOn DESC");
            history.DataBind();
            notes.DataSource = Db.Query("SELECT Author, Body, CreatedOn FROM dbo.AssetNotes WHERE AssetId = " + Id + " ORDER BY CreatedOn");
            notes.DataBind();
        }
        catch (Exception ex)
        {
            found.Visible = false;
            error.Text = "Error loading asset: " + Db.H(ex.Message);
            error.Visible = true;
        }
    }

    protected void AddNote_Click(object sender, EventArgs e)
    {
        if (noteBody.Text.Trim() == "") return;
        Db.Execute("INSERT INTO dbo.AssetNotes (AssetId, Author, Body) VALUES (" + Id + ", N'" +
                   CurrentUser.Name.Replace("'", "''") + "', N'" + noteBody.Text.Replace("'", "''") + "')");
        Response.Redirect(Request.RawUrl);
    }
}
