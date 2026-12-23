<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Assets.aspx.cs" Inherits="AssetsPage" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <h1>Assets</h1>
  <div class="toolbar">
    <asp:TextBox runat="server" ID="q" placeholder="Tag, serial, model, hostname or person" />
    <asp:DropDownList runat="server" ID="category">
      <asp:ListItem Value="">All categories</asp:ListItem>
      <asp:ListItem>Laptop</asp:ListItem><asp:ListItem>Desktop</asp:ListItem><asp:ListItem>Monitor</asp:ListItem>
      <asp:ListItem>Phone</asp:ListItem><asp:ListItem>Tablet</asp:ListItem><asp:ListItem>Printer</asp:ListItem>
      <asp:ListItem>Network</asp:ListItem><asp:ListItem>Server</asp:ListItem>
    </asp:DropDownList>
    <asp:Button runat="server" Text="Search" OnClick="Search_Click" CssClass="btn" />
  </div>
  <p class="muted"><asp:Literal runat="server" ID="summary" /></p>
  <asp:Label runat="server" ID="error" CssClass="error" Visible="false" />
  <asp:GridView runat="server" ID="results" CssClass="grid" GridLines="None" AutoGenerateColumns="false">
    <Columns>
      <asp:HyperLinkField DataTextField="AssetTag" DataNavigateUrlFields="AssetId" DataNavigateUrlFormatString="~/Asset.aspx?id={0}" HeaderText="Tag" />
      <asp:BoundField DataField="Category" HeaderText="Category" />
      <asp:BoundField DataField="Model" HeaderText="Model" />
      <asp:BoundField DataField="SerialNumber" HeaderText="Serial" />
      <asp:BoundField DataField="Status" HeaderText="Status" />
      <asp:BoundField DataField="AssignedTo" HeaderText="Assigned to" />
      <asp:BoundField DataField="Location" HeaderText="Location" />
    </Columns>
  </asp:GridView>
</asp:Content>
