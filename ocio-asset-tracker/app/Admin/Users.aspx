<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Users.aspx.cs" Inherits="AdminUsersPage" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <h1>Application users</h1>
  <asp:Label runat="server" ID="denied" CssClass="error" Visible="false">Administrators only.</asp:Label>
  <asp:PlaceHolder runat="server" ID="body">
    <p class="muted">Password hashes are shown so the service desk can confirm a reset took effect.</p>
    <asp:GridView runat="server" ID="grid" CssClass="grid" GridLines="None" />
  </asp:PlaceHolder>
</asp:Content>
