from pages.base_page import BasePage


class ExternalFreightPage(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.external_freight_summary_id = ".cluster-details"
        self.cluster_id = "external-freight_map_cluster-pin"

    def external_freight_summary(self):
        return self.page.locator(self.external_freight_summary_id)

    def freight_locations(self):
        return self.page.locator('[class="external-pin"]').all()

    def location_clusters(self):
        return self.page.get_by_test_id(self.cluster_id).all()

    def northeast(self):
        return self.page.get_by_text("Northeast", exact=True)

    def north(self):
        return self.page.get_by_text("North", exact=True)

    def east(self):
        return self.page.get_by_text("East", exact=True)

    def southwest(self):
        return self.page.get_by_text("Southwest", exact=True)

    def south(self):
        return self.page.get_by_text("South", exact=True)

    def southeast(self):
        return self.page.get_by_text("Southeast", exact=True)

    def west(self):
        return self.page.get_by_text("West", exact=True)

    def northwest(self):
        return self.page.get_by_text("Northwest", exact=True)
