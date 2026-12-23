using System;
using System.Configuration;
using System.Data;
using System.Data.SqlClient;
using System.Security.Cryptography;
using System.Text;
using System.Web;

/// <summary>
/// Data access for the asset tracker. Written "the 2009 way" on purpose:
/// most callers build SQL by string concatenation (DCDTI-STD-001 §7.3).
/// </summary>
public static class Db
{
    public static string ConnectionString
    {
        get { return ConfigurationManager.ConnectionStrings["AssetTracker"].ConnectionString; }
    }

    public static DataTable Query(string sql)
    {
        using (var conn = new SqlConnection(ConnectionString))
        using (var cmd = new SqlCommand(sql, conn))
        using (var da = new SqlDataAdapter(cmd))
        {
            var t = new DataTable();
            da.Fill(t);
            return t;
        }
    }

    public static object Scalar(string sql)
    {
        using (var conn = new SqlConnection(ConnectionString))
        using (var cmd = new SqlCommand(sql, conn))
        {
            conn.Open();
            return cmd.ExecuteScalar();
        }
    }

    public static int Execute(string sql)
    {
        using (var conn = new SqlConnection(ConnectionString))
        using (var cmd = new SqlCommand(sql, conn))
        {
            conn.Open();
            return cmd.ExecuteNonQuery();
        }
    }

    public static string Md5(string s)
    {
        using (var md5 = MD5.Create())
        {
            var b = md5.ComputeHash(Encoding.UTF8.GetBytes(s));
            var sb = new StringBuilder();
            foreach (var x in b) sb.Append(x.ToString("x2"));
            return sb.ToString();
        }
    }

    public static string H(object o)
    {
        return HttpUtility.HtmlEncode(o == null || o == DBNull.Value ? "" : o.ToString());
    }
}

/// <summary>Who is signed in. The role lives in a plain cookie the browser can edit.</summary>
public static class CurrentUser
{
    public const string RoleCookie = "AT_Role";

    public static string Name
    {
        get
        {
            var u = HttpContext.Current.User;
            return u != null && u.Identity.IsAuthenticated ? u.Identity.Name : "";
        }
    }

    public static string Role
    {
        get
        {
            var c = HttpContext.Current.Request.Cookies[RoleCookie];
            return c == null ? "viewer" : c.Value;
        }
    }

    public static bool IsAdmin { get { return Role == "admin"; } }
    public static bool CanEdit { get { return Role == "admin" || Role == "clerk"; } }
}
