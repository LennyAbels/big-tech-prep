// LeetCode 700: Search in a Binary Search Tree
// Time: O(H) | Space: O(1)
public class SearchInBST {

    static class TreeNode {
        int val;
        TreeNode left;
        TreeNode right;
        TreeNode(int val) { this.val = val; }
    }

    public TreeNode searchBST(TreeNode root, int val) {
        TreeNode curr = root;
        while (curr != null && curr.val != val) {
            curr = (val < curr.val) ? curr.left : curr.right;
        }
        return curr;
    }
}
