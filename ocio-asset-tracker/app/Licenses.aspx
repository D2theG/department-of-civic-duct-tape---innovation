<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Licenses.aspx.cs" Inherits="LicensesPage" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <h1>Software licenses</h1>
  <p class="muted">Keys are masked on screen. Clerks can export the full list for vendor true-ups:
    <a href="Export.ashx?format=csv">Download CSV</a></p>
  <asp:GridView runat="server" ID="grid" CssClass="grid" GridLines="None" />
</asp:Content>
