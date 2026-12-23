<%@ WebHandler Language="C#" Class="LicenseExport" %>
using System;
using System.Data;
using System.Text;
using System.Web;

// Full license export, keys included. Open to anonymous users (see Web.config):
// "nobody knows the URL".
public class LicenseExport : IHttpHandler
{
    public bool IsReusable { get { return true; } }

    public void ProcessRequest(HttpContext context)
    {
        DataTable t = Db.Query("SELECT l.LicenseId, l.Product, l.Vendor, l.LicenseKey, l.Seats, l.SeatsUsed, l.ExpiresOn, " +
                               "l.CostCenter, e.Email AS OwnerEmail FROM dbo.SoftwareLicenses l " +
                               "JOIN dbo.Employees e ON e.EmployeeId = l.OwnerEmployeeId ORDER BY l.LicenseId");
        var sb = new StringBuilder();
        for (int c = 0; c < t.Columns.Count; c++) sb.Append(c == 0 ? "" : ",").Append(t.Columns[c].ColumnName);
        sb.Append("\r\n");
        foreach (DataRow r in t.Rows)
        {
            for (int c = 0; c < t.Columns.Count; c++)
            {
                object v = r[c];
                string s = v is DateTime ? ((DateTime)v).ToString("yyyy-MM-dd") : Convert.ToString(v);
                sb.Append(c == 0 ? "" : ",").Append('"').Append(s.Replace("\"", "\"\"")).Append('"');
            }
            sb.Append("\r\n");
        }
        context.Response.ContentType = "text/csv";
        context.Response.AddHeader("Content-Disposition", "attachment; filename=dcdti-software-licenses.csv");
        context.Response.Write(sb.ToString());
    }
}
