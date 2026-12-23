<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Default.aspx.cs" Inherits="DashboardPage" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <h1>Dashboard</h1>
  <div class="tiles">
    <div class="tile"><span><asp:Literal runat="server" ID="total" /></span>assets on record</div>
    <div class="tile"><span><asp:Literal runat="server" ID="inUse" /></span>in use</div>
    <div class="tile"><span><asp:Literal runat="server" ID="stock" /></span>in stock</div>
    <div class="tile warn"><span><asp:Literal runat="server" ID="lost" /></span>lost or in repair</div>
    <div class="tile warn"><span><asp:Literal runat="server" ID="expiring" /></span>licenses expiring in 90 days</div>
  </div>
  <section class="card">
    <h2>By category</h2>
    <asp:GridView runat="server" ID="byCategory" CssClass="grid" GridLines="None" />
  </section>
  <section class="card">
    <h2>Recently noted</h2>
    <asp:GridView runat="server" ID="recentNotes" CssClass="grid" GridLines="None" AutoGenerateColumns="false">
      <Columns>
        <asp:HyperLinkField DataTextField="AssetTag" DataNavigateUrlFields="AssetId" DataNavigateUrlFormatString="~/Asset.aspx?id={0}" HeaderText="Asset" />
        <asp:BoundField DataField="Author" HeaderText="By" />
        <asp:BoundField DataField="CreatedOn" HeaderText="When" DataFormatString="{0:yyyy-MM-dd}" />
      </Columns>
    </asp:GridView>
  </section>
</asp:Content>
