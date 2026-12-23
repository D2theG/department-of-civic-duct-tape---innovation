<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Asset.aspx.cs" Inherits="AssetPage" ValidateRequest="false" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <p><a href="Assets.aspx">&larr; All assets</a></p>
  <asp:Label runat="server" ID="error" CssClass="error" Visible="false" />
  <asp:PlaceHolder runat="server" ID="found">
    <h1><asp:Literal runat="server" ID="tag" /></h1>
    <section class="card">
      <asp:DetailsView runat="server" ID="details" CssClass="grid details" GridLines="None" AutoGenerateRows="true" />
    </section>
    <section class="card">
      <h2>Assignment history</h2>
      <asp:GridView runat="server" ID="history" CssClass="grid" GridLines="None" EmptyDataText="Never assigned." />
    </section>
    <section class="card">
      <h2>Notes</h2>
      <asp:Repeater runat="server" ID="notes">
        <ItemTemplate>
          <div class="note">
            <div class="meta"><%# Db.H(Eval("Author")) %> &middot; <%# Eval("CreatedOn", "{0:yyyy-MM-dd HH:mm}") %></div>
            <div class="body"><%# Eval("Body") %></div>
          </div>
        </ItemTemplate>
      </asp:Repeater>
      <asp:PlaceHolder runat="server" ID="addNote">
        <p class="muted">Basic HTML is allowed so technicians can format their notes.</p>
        <asp:TextBox runat="server" ID="noteBody" TextMode="MultiLine" Rows="3" />
        <asp:Button runat="server" Text="Add note" OnClick="AddNote_Click" CssClass="btn" />
      </asp:PlaceHolder>
    </section>
  </asp:PlaceHolder>
</asp:Content>
