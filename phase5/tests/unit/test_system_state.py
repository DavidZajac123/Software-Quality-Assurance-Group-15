from state.system_state import SystemState
from state.user_account import UserAccount
from state.user_type import UserType
from state.game_listing import GameListing
from state.owned_game import OwnedGame


class TestInit:
    """Tests the initialization of SystemState."""

    def test_init_with_records(self):
        accounts = [
            UserAccount("Buyer1", UserType.BUY_STANDARD, 2000)
        ]
        listings = [
            GameListing("Minecraft", "Buyer1", 5000)
        ]
        collection = [
            OwnedGame("Terraria", "Buyer1")
        ]

        state = SystemState(accounts, listings, collection)

        assert state.accounts() == accounts
        assert state.listings() == listings
        assert state.collection() == collection

    def test_init_empty(self):
        state = SystemState([], [], [])

        assert state.accounts() == []
        assert state.listings() == []
        assert state.collection() == []


class TestAccounts:
    """Tests the retrieval of all accounts."""

    def test_accounts_returns_file_order(self, make_state):
        state = make_state()

        assert [account.username for account in state.accounts()] == [
            "AdminUser", "FullUser", "Seller1", "Buyer1"
        ]


class TestListings:
    """Tests the retrieval of all game listings."""

    def test_listings_returns_file_order(self, make_state):
        state = make_state()

        assert state.listings() == [
            GameListing("Minecraft", "Seller1", 5000),
            GameListing("Terraria", "FullUser", 1000)
        ]


class TestCollection:
    """Tests the retrieval of all owned games."""

    def test_collection_returns_owned_games(self, make_state):
        state = make_state()

        assert state.collection() == [
            OwnedGame("Terraria", "Buyer1")
        ]


class TestFindAccount:
    """Tests searching for an account by username."""

    def test_find_existing_account(self, make_state):
        state = make_state()

        assert state.find_account("Buyer1") == UserAccount(
            "Buyer1", UserType.BUY_STANDARD, 2000
        )

    def test_find_nonexistent_account(self, make_state):
        state = make_state()

        assert state.find_account("UnknownUser") is None


class TestAddAccount:
    """Tests adding a new account."""

    def test_add_account_appends_account(self, make_state):
        state = make_state()
        account = UserAccount(
            "NewUser", UserType.FULL_STANDARD, 0
        )

        state.add_account(account)

        assert len(state.accounts()) == 5
        assert state.accounts()[-1] == account


class TestRemoveAccount:
    """Tests removing an account and its associated records."""

    def test_remove_account_and_associated_records(self, make_state):
        state = make_state()

        # Give Seller1 owned games in addition to its listing.
        state.add_owned_game(OwnedGame("Minecraft", "Seller1"))
        state.add_owned_game(OwnedGame("Portal", "Seller1"))

        state.remove_account("Seller1")

        assert [account.username for account in state.accounts()] == [
            "AdminUser", "FullUser", "Buyer1"
        ]
        assert state.listings() == [
            GameListing("Terraria", "FullUser", 1000)
        ]
        assert state.collection() == [
            OwnedGame("Terraria", "Buyer1")
        ]

    def test_remove_nonexistent_account(self, make_state):
        state = make_state()

        # Save the original records for comparison.
        accounts = state.accounts().copy()
        listings = state.listings().copy()
        collection = state.collection().copy()

        state.remove_account("UnknownUser")

        assert state.accounts() == accounts
        assert state.listings() == listings
        assert state.collection() == collection


class TestChangeCredit:
    """Tests changes to account balances."""

    def test_change_credit_positive(self, make_state):
        state = make_state()

        state.change_credit("Buyer1", 1000)

        assert state.find_account("Buyer1").credit_cents == 3000

    def test_change_credit_negative(self, make_state):
        state = make_state()

        state.change_credit("Buyer1", -500)

        assert state.find_account("Buyer1").credit_cents == 1500

    def test_change_credit_to_zero(self, make_state):
        state = make_state()

        state.change_credit("Buyer1", -2000)

        assert state.find_account("Buyer1").credit_cents == 0

    def test_change_credit_nonexistent_account(self, make_state):
        state = make_state()

        state.change_credit("UnknownUser", 1000)

        assert [account.credit_cents for account in state.accounts()] == [
            100000, 10000, 5000, 2000
        ]


class TestFindListing:
    """Tests searching for a game listing."""

    def test_find_existing_listing(self, make_state):
        state = make_state()

        assert state.find_listing("Terraria") == GameListing(
            "Terraria", "FullUser", 1000
        )

    def test_find_nonexistent_listing(self, make_state):
        state = make_state()

        assert state.find_listing("UnknownGame") is None


class TestAddListing:
    """Tests adding a new game listing."""

    def test_add_listing_appends_listing(self, make_state):
        state = make_state()
        listing = GameListing("Portal", "FullUser", 2000)

        state.add_listing(listing)

        assert len(state.listings()) == 3
        assert state.listings()[-1] == listing


class TestOwnsGame:
    """Tests checking whether a user owns a game."""

    def test_owns_existing_game(self, make_state):
        state = make_state()

        assert state.owns_game("Buyer1", "Terraria") is True

    def test_owns_game_wrong_owner(self, make_state):
        state = make_state()

        assert state.owns_game("FullUser", "Terraria") is False

    def test_owns_game_not_in_collection(self, make_state):
        state = make_state()

        assert state.owns_game("Buyer1", "Minecraft") is False


class TestAddOwnedGame:
    """Tests adding a game to a user's collection."""

    def test_add_owned_game_appends_game(self, make_state):
        state = make_state()
        owned_game = OwnedGame("Minecraft", "Buyer1")

        state.add_owned_game(owned_game)

        assert state.collection() == [
            OwnedGame("Terraria", "Buyer1"),
            OwnedGame("Minecraft", "Buyer1")
        ]
